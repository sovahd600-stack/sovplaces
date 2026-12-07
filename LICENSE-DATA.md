# Лицензия на данные / Data license

Файл `places.sqlite` и словарь `old_names.py` распространяются на условиях
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
Полный текст: https://creativecommons.org/licenses/by/4.0/legalcode

## Обязательная строка об источнике

Если вы используете базу или её часть, укажите:

> Данные: GeoNames (geonames.org), CC BY 4.0

Основа базы (названия, координаты, зоны, число жителей, альтернативные написания) взята из выгрузок GeoNames
(https://www.geonames.org/, https://download.geonames.org/export/dump/), лицензия CC BY 4.0.
Мы привели данные к одному виду: выбрали русские названия, сжали строки, добавили поисковые ключи.

## Что добавлено нами

Словарь прежних и советских названий (`old_names.py`, строки «Ленинакан -> Гюмри» и подобные) составлен вручную.
Он тоже под CC BY 4.0. Указывайте сразу двух: «GeoNames (geonames.org), CC BY 4.0; словарь старых названий: sovahd.ru, CC BY 4.0».

Код (`sovplaces.py`, `build.py`, тесты) под лицензией MIT, см. `LICENSE`.

## English

The database `places.sqlite` and the dictionary `old_names.py` are licensed under CC BY 4.0.
The base data comes from GeoNames (geonames.org), also CC BY 4.0, so you must credit it:
"Data: GeoNames (geonames.org), CC BY 4.0". The dictionary of former names is our own addition, same license.
