"""sovplaces: поиск населённых пунктов бывшего СССР и перевод местного времени в UTC.

Только стандартная библиотека. База places.sqlite открывается на чтение и в память не грузится.
Данные: GeoNames (geonames.org), CC BY 4.0. Код: MIT."""
import re
import sqlite3
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DB_PATH = Path(__file__).parent / "places.sqlite"
_db = None

_SQL = """SELECT n.key, n.old, p.id, p.name, c.s, a1.s, a2.s, p.lat, p.lon, t.s, p.pop
          FROM names n JOIN places p ON p.id = n.place JOIN strs c ON c.id = p.country
          LEFT JOIN strs a1 ON a1.id = p.admin1 LEFT JOIN strs a2 ON a2.id = p.admin2 JOIN strs t ON t.id = p.tz
          WHERE {} ORDER BY p.pop DESC LIMIT 500"""


def norm(s: str) -> str:
    """Ключ поиска: без регистра, диакритики и апострофов; ё=е; дефис=пробел. «й» не разбирается на «и» и значок."""
    s = s.lower().replace("ё", "е").replace("й", "\0")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).replace("\0", "й")
    s = re.sub(r"['’ʼ`ʻʹ\"«»]", "", s).replace("-", " ")
    return " ".join(s.split())


_TR = dict(zip("абвгдеёзийклмнопрстуфыэ", "abvgdeeziyklmnoprstufye"))
_TR.update({"ж": "zh", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ь": "", "ю": "yu", "я": "ya"})


def translit(text: str) -> str:
    """Латиница по упрощённой схеме. Нужна для пунктов, которые в GeoNames есть только латиницей (Ткварчели -> tkvarcheli)."""
    return "".join(_TR.get(ch, ch) for ch in norm(text))


def _conn(path=None):
    global _db
    if path is not None:
        return sqlite3.connect(f"file:{path}?mode=ro&immutable=1", uri=True)
    if _db is None:
        _db = sqlite3.connect(f"file:{DB_PATH}?mode=ro&immutable=1", uri=True, check_same_thread=False)
    return _db


def search(query: str, limit: int = 10, db_path=None) -> list[dict]:
    """Пункты по началу названия (в том числе прежнего и латиницей). Порядок: сначала те, у кого введённое слово
    есть среди прежних названий (Ленинакан -> Гюмри), потом совпавшие целиком, потом по числу жителей.

    Поля: name, old_name (прежнее название, если искали по нему), country, region, district, lat, lon, tz, population."""
    q = norm(query)
    if not q:
        return []
    con = _conn(db_path)
    out = _search_key(con, q, limit)
    if not out and re.search("[а-я]", q):
        out = _search_key(con, translit(q), limit)
    return out


def _search_key(con, q: str, limit: int) -> list[dict]:
    rows = con.execute(_SQL.format("n.key = ?"), (q,)).fetchall() \
        + con.execute(_SQL.format("n.key > ? AND n.key < ?"), (q, q + "￿")).fetchall()
    found: dict[int, tuple] = {}
    for key, old, pid, name, country, region, district, lat, lon, tz, pop in rows:
        exact = key == q
        rank = (0 if exact and old else 1 if exact else 2, -pop)
        if pid not in found or rank < found[pid][0]:
            found[pid] = (rank, {"id": pid, "name": name, "old_name": old if exact else None, "country": country,
                                 "region": region or "", "district": district or "", "lat": lat, "lon": lon,
                                 "tz": tz, "population": pop})
    out = [v[1] for v in sorted(found.values(), key=lambda v: v[0])]
    return out[:limit]


def to_utc(year: int, month: int, day: int, hour: int, minute: int, tz: str) -> datetime:
    """Местное время рождения -> UTC с учётом исторических правил зоны (самарское «московское» время 1989-1991 и т. п.).
    Для несуществующего времени берётся fold=0: так datetime трактует минуту, пропавшую при переводе часов."""
    local = datetime(year, month, day, hour, minute, tzinfo=ZoneInfo(tz), fold=0)
    return local.astimezone(timezone.utc)


def check_local(year: int, month: int, day: int, hour: int, minute: int, tz: str) -> str:
    """'ok', 'nonexistent' (такой минуты не было: часы перевели вперёд) или 'ambiguous' (минута была дважды)."""
    z = ZoneInfo(tz)
    a = datetime(year, month, day, hour, minute, tzinfo=z, fold=0)
    b = datetime(year, month, day, hour, minute, tzinfo=z, fold=1)

    def roundtrip(dt):
        back = dt.astimezone(timezone.utc).astimezone(z)
        return (back.hour, back.minute) == (hour, minute)

    if not roundtrip(a) or not roundtrip(b):
        return "nonexistent"
    if a.utcoffset() != b.utcoffset():
        return "ambiguous"
    return "ok"
