import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sovplaces import check_local, norm, search, to_utc  # noqa: E402


@pytest.mark.parametrize("q,new,country", [
    ("Ленинакан", "Гюмри", "Армения"), ("Фрунзе", "Бишкек", "Кыргызстан"),
    ("Ленинград", "Санкт-Петербург", "Россия"), ("Куйбышев", "Самара", "Россия")])
def test_soviet_name_gives_current_city(q, new, country):
    first = search(q)[0]
    assert (first["name"], first["country"], first["old_name"]) == (new, country, q)


def test_tokmok_and_tkvarcheli():
    assert search("Токмок")[0]["country"] == "Кыргызстан"
    r = search("Ткварчели")[0]
    assert r["region"] == "Абхазия" and r["tz"]


def test_fields_and_normalisation():
    r = search("гюмри")[0]
    assert {"name", "old_name", "country", "region", "district", "lat", "lon", "tz"} <= set(r)
    assert abs(r["lat"] - 40.78) < 0.2 and r["tz"] == "Asia/Yerevan"
    assert norm("Усть-Кокса") == "усть кокса" and norm("Tqvarch'eli") == "tqvarcheli" and norm("Ёлка") == "елка"


def test_empty_query():
    assert search("   ") == []


def test_to_utc():
    assert to_utc(1990, 1, 15, 12, 0, "Europe/Samara") == datetime(1990, 1, 15, 9, 0, tzinfo=timezone.utc)
    assert to_utc(1990, 7, 15, 12, 0, "Europe/Moscow") == datetime(1990, 7, 15, 8, 0, tzinfo=timezone.utc)


def test_check_local():
    assert check_local(1990, 3, 25, 2, 30, "Europe/Moscow") == "nonexistent"
    assert check_local(1990, 9, 30, 2, 30, "Europe/Moscow") == "ambiguous"
    assert check_local(1990, 5, 1, 12, 0, "Europe/Moscow") == "ok"
