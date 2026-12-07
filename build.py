"""Собирает places.sqlite из дампов GeoNames (CC BY 4.0).

Запуск: python build.py <папка_с_дампами> [выходной_файл]
В папке: main/XX.txt (https://download.geonames.org/export/dump/XX.zip),
         alt/XX.txt (https://download.geonames.org/export/dump/alternatenames/XX.zip), где XX — код страны из COUNTRIES.
Ключи поиска: русские и прочие кириллические названия, латиница без диакритики и апострофов, прежние названия."""
import os
import re
import sqlite3
import sys
from collections import defaultdict

from old_names import OLD_NAMES
from sovplaces import norm

COUNTRIES = {"RU": "Россия", "UA": "Украина", "BY": "Беларусь", "KZ": "Казахстан", "UZ": "Узбекистан", "KG": "Кыргызстан",
             "TJ": "Таджикистан", "TM": "Туркменистан", "AZ": "Азербайджан", "AM": "Армения", "GE": "Грузия", "MD": "Молдова",
             "LV": "Латвия", "LT": "Литва", "EE": "Эстония"}
SKIP_LANG = {"link", "post", "iata", "icao", "faac", "tcid", "wkdt", "unlc", "abbr", "phon", "piny"}
CYR_ORDER = ("ru", "", "uk", "be", "bg", "kk", "tg", "ky", "mn", "sr")   # чем показывать название, если нет русского


def is_cyr(s): return bool(re.search("[а-яё]", s, re.I))
def is_key(s): return len(s) >= 2 and re.fullmatch(r"[a-zа-я0-9 .()]+", s) is not None


def load(root, cc):
    with open(f"{root}/main/{cc}.txt", encoding="utf-8") as f:
        rows = [ln.rstrip("\n").split("\t") for ln in f]
    alts = defaultdict(list)
    with open(f"{root}/alt/{cc}.txt", encoding="utf-8") as f:
        for ln in f:
            p = ln.rstrip("\n").split("\t")
            p += [""] * (10 - len(p))
            if p[2] not in SKIP_LANG:   # gid: (язык, имя, основное, разговорное, историческое)
                alts[int(p[1])].append((p[2], p[3], p[4] == "1", p[6] == "1", p[7] == "1"))
    return rows, alts


def ru_name(gid, alts):
    for lang in CYR_ORDER:
        named = [a for a in alts.get(gid, ()) if a[0] == lang and is_cyr(a[1]) and not a[3] and not a[4]]
        if named:
            return sorted(named, key=lambda a: (not a[2], len(a[1])))[0][1]
    return None


def admin_name(gid, alts):
    """Название региона: полное («Нижегородская область»), а не падежные и сокращённые формы."""
    full = [a[1] for a in alts.get(gid, ()) if a[0] == "ru" and re.search(r"(област|край|округ)", a[1], re.I) and not a[4]]
    name = sorted(full, key=len)[0] if full else ru_name(gid, alts)
    return (name or "").replace(" Область", " область").replace(" Край", " край")


def main(root, out="places.sqlite"):
    if os.path.exists(out):
        os.remove(out)
    db = sqlite3.connect(out)
    db.executescript("""PRAGMA page_size=4096; PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF;
        CREATE TABLE strs(id INTEGER PRIMARY KEY, s TEXT);
        CREATE TABLE places(id INTEGER PRIMARY KEY, name TEXT, country INT, admin1 INT, admin2 INT, lat REAL, lon REAL, tz INT, pop INT);
        CREATE TABLE names(key TEXT, place INT, old TEXT, PRIMARY KEY(key, place)) WITHOUT ROWID;""")
    ids = {}

    def sid(s):
        if not s:
            return 0
        if s not in ids:
            ids[s] = len(ids) + 1
            db.execute("INSERT INTO strs VALUES(?,?)", (ids[s], s))
        return ids[s]

    by_latin, total = {}, 0
    for cc, country in COUNTRIES.items():
        rows, alts = load(root, cc)
        a1, a2 = {}, {}
        for r in rows:
            if r[6] == "A" and r[7] == "ADM1":
                a1[r[10]] = admin_name(int(r[0]), alts) or r[1]
            elif r[6] == "A" and r[7] == "ADM2":
                a2[(r[10], r[11])] = ru_name(int(r[0]), alts) or r[1]
        batch_p, batch_n = [], []
        for r in rows:
            if r[6] != "P":
                continue
            gid, tz = int(r[0]), r[17]
            if not tz:
                continue
            name = ru_name(gid, alts) or r[1]
            adm1 = a1.get(r[10], "")
            if cc == "UA" and "Крым" in adm1:
                adm1 = "Крым"
            if cc == "GE" and r[10] == "02":
                adm1 = "Абхазия"
            batch_p.append((gid, name, sid(country), sid(adm1), sid(a2.get((r[10], r[11]), "")),
                            round(float(r[4]), 5), round(float(r[5]), 5), sid(tz), int(r[14] or 0)))
            keys = {}
            for s in [r[1], r[2], *r[3].split(",")]:
                keys.setdefault(norm(s), None)
            for lang, s, _pref, _coll, hist in alts.get(gid, ()):
                k = norm(s)
                if hist and is_cyr(s):
                    keys[k] = s
                else:
                    keys.setdefault(k, None)
            batch_n += [(k, gid, old) for k, old in keys.items() if is_key(k)]
            latin = by_latin.get((cc, norm(r[2])))
            if not latin or latin[1] < int(r[14] or 0):
                by_latin[(cc, norm(r[2]))] = (gid, int(r[14] or 0))
        db.executemany("INSERT INTO places VALUES(?,?,?,?,?,?,?,?,?)", batch_p)
        db.executemany("INSERT OR IGNORE INTO names VALUES(?,?,?)", batch_n)
        total += len(batch_p)
        print(cc, len(batch_p), flush=True)
    for old, (latin, cc) in OLD_NAMES.items():
        hit = by_latin.get((cc, norm(latin)))
        if not hit:
            print("  нет цели для", old, latin, cc)
            continue
        current = db.execute("SELECT name FROM places WHERE id=?", (hit[0],)).fetchone()[0]
        shown = None if norm(current) == norm(old) else old
        db.execute("INSERT OR REPLACE INTO names VALUES(?,?,?)", (norm(old), hit[0], shown))
    db.commit()
    db.execute("VACUUM")
    print("всего", total, "имён", db.execute("SELECT count(*) FROM names").fetchone()[0], "МБ", os.path.getsize(out) // 2**20)
    db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], *sys.argv[2:3])
