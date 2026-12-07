# sovplaces

База населённых пунктов бывшего СССР: 342 453 пункта в 15 странах, у каждого координаты, зона IANA и все написания, какие нашлись в GeoNames. Плюс словарь советских названий: Ленинакан найдётся как Гюмри, Фрунзе как Бишкек. Один файл SQLite и модуль на стандартной библиотеке Python, сеть не нужна.

## Зачем

Геокодеры плохо находят места по названиям из старых документов. Для «Ленинакан» они возвращают одноимённое село в Ростовской области, для «Фрунзе» какой-нибудь посёлок, а человек родился в Армении или Киргизии. Часовой пояс и координаты после этого неверные. Токмок в справочниках записан как Токмак, Ткварчели как Ткуарчал, и поиск по документному написанию ничего не находит.

База собрана, чтобы такие запросы находили нужный город с первой подсказки. Рядом лежат две функции для перевода местного времени в UTC с историей поясов: Самара зимой 1990 года жила по московскому времени, а не по самарскому.

## Цифры

- 342 453 населённых пункта, 15 стран (Россия, Украина, Беларусь, Казахстан, Узбекистан, Кыргызстан, Таджикистан, Туркменистан, Азербайджан, Армения, Грузия, Молдова, Латвия, Литва, Эстония);
- около 1,09 млн поисковых ключей: русские, местные и латинские написания;
- 68 прежних названий в словаре, например Ленинград, Куйбышев, Свердловск, Фрунзе, Сталинабад, Целиноград;
- файл `places.sqlite` 41 МБ, при поиске в память не загружается.

## Пример

```python
from sovplaces import search, to_utc, check_local

r = search("Ленинакан")[0]
print(r["name"], r["old_name"], r["country"], r["tz"])   # Гюмри Ленинакан Армения Asia/Yerevan

print(to_utc(1990, 1, 15, 12, 0, "Europe/Samara"))        # 1990-01-15 09:00:00+00:00
print(check_local(1990, 3, 25, 2, 30, "Europe/Moscow"))   # nonexistent: часы перевели с 2:00 на 3:00
print(check_local(1990, 9, 30, 2, 30, "Europe/Moscow"))   # ambiguous: эта минута была дважды
```

`search(query, limit=10)` ищет по началу названия: регистр, «ё» и «е», дефис и пробел, диакритика не различаются. Сначала идут пункты, у которых введённое слово есть среди прежних названий, затем точные совпадения, затем остальные по числу жителей. Если кириллическое слово ничего не нашло, оно пробуется латиницей (так находится Ткварчели). Результат: словарь с полями `name`, `old_name`, `country`, `region`, `district`, `lat`, `lon`, `tz`, `population`.

`to_utc(год, месяц, день, час, минута, зона)` возвращает момент в UTC с учётом исторических правил зоны. `check_local(...)` возвращает `ok`, `nonexistent` (такой минуты не было) или `ambiguous` (была дважды). Какой из двух вариантов верен для двойного времени, код не знает, это решать вам.

Нужен Python 3.9+ и актуальный `tzdata` (в Windows пакет ставится отдельно: `pip install tzdata`).

## Схема базы

- `strs(id, s)`: общий справочник строк (страны, регионы, районы, зоны);
- `places(id, name, country, admin1, admin2, lat, lon, tz, pop)`: пункт; `id` совпадает с идентификатором GeoNames, остальные поля-числа кроме координат и `pop` ссылаются на `strs`;
- `names(key, place, old)`: ключи поиска; `old` заполнено, если ключ служит прежним названием пункта.

## Как пересобрать

1. Скачайте дампы GeoNames для нужных стран: `https://download.geonames.org/export/dump/XX.zip` (положить `XX.txt` в `dumps/main/`) и `https://download.geonames.org/export/dump/alternatenames/XX.zip` (в `dumps/alt/`). `XX` из списка `COUNTRIES` в `build.py`.
2. `python build.py dumps` создаст новый `places.sqlite`.

Прежние названия лежат в `old_names.py`: слева название из документов, справа нынешнее латиницей как в GeoNames и код страны. Если цель не найдена, сборщик напишет «нет цели». Правки и дополнения словаря принимаются.

Тесты: `pip install pytest`, затем `pytest`.

## Известные ограничения

- Абхазия. В GeoNames Сухум отнесён к зоне `Europe/Moscow`, а Ткварчели к `Asia/Tbilisi`. До 2005 года для обоих, судя по истории перевода часов, верна тбилисская зона. Мы пока не исправляли это в данных, смещение лучше показывать рядом с названием места, чтобы его можно было проверить глазами.
- Зона в базе одна на пункт, текущая по GeoNames. Исторические правила подставляет `zoneinfo` по этой зоне. Если пункт когда-то перешёл из одной зоны в другую (например, из-за смены границ), результат до перехода может быть неверным.
- Если времени рождения в документах нет, это отдельный вопрос: база его не решает, берите расчётный момент по своему правилу (мы берём полдень и помечаем неточные места).
- В словаре 68 прежних названий, это самые частые. Малоизвестные переименования села или посёлка придётся добавлять.
- Названия пунктов без русского написания в GeoNames показаны латиницей или на местном языке.

## Лицензии

- Код (`sovplaces.py`, `build.py`, тесты): MIT, см. `LICENSE`.
- Данные (`places.sqlite`): CC BY 4.0. Если используете базу, укажите строку: **Данные: GeoNames (geonames.org), CC BY 4.0**.
- Наши добавления (словарь старых названий `old_names.py`): тоже CC BY 4.0.

Подробнее в `LICENSE-DATA.md`.

---

## English

sovplaces is a SQLite database of 342,453 populated places in 15 former Soviet republics (coordinates, IANA zone, all name spellings found in GeoNames), plus a dictionary of Soviet-era names. Search for "Ленинакан" returns Gyumri, Armenia, where many geocoders return a village in Rostov Oblast. The Python module uses only the standard library and opens the database read-only.

```python
from sovplaces import search, to_utc, check_local
search("Фрунзе")[0]["name"]                        # Бишкек
to_utc(1990, 1, 15, 12, 0, "Europe/Samara")        # 09:00 UTC (Samara used Moscow time then)
check_local(1990, 3, 25, 2, 30, "Europe/Moscow")   # "nonexistent"
```

Rebuild: put GeoNames dumps into `dumps/main` and `dumps/alt`, run `python build.py dumps`. Known limits: Abkhazia time zones come from GeoNames as is (Sukhumi `Europe/Moscow`, Tkvarcheli `Asia/Tbilisi`; before 2005 Tbilisi time is correct for both); birth time of day is out of scope. Code: MIT. Data: CC BY 4.0, attribution required: "Data: GeoNames (geonames.org), CC BY 4.0".

---

База сделана для сервиса sovahd.ru — расчёт карты Дизайна Человека по дате рождения: https://sovahd.ru/rasschitat?utm_source=github
