"""Словарь советских и прежних названий: как писали в документах -> (нынешнее название латиницей, как в GeoNames; код страны).

Составлен вручную. Лицензия: CC BY 4.0, как и вся база. Допишите строку и пересоберите базу: python build.py <папка с дампами>.
Если в базе нет пункта с таким латинским названием в этой стране, сборщик напишет «нет цели» и пропустит строку."""

OLD_NAMES = {
    "Ленинград": ("Saint Petersburg", "RU"), "Петроград": ("Saint Petersburg", "RU"), "Свердловск": ("Yekaterinburg", "RU"),
    "Куйбышев": ("Samara", "RU"), "Горький": ("Nizhniy Novgorod", "RU"), "Калинин": ("Tver", "RU"),
    "Сталинград": ("Volgograd", "RU"), "Царицын": ("Volgograd", "RU"), "Загорск": ("Sergiyev Posad", "RU"),
    "Андропов": ("Rybinsk", "RU"), "Брежнев": ("Naberezhnyye Chelny", "RU"), "Устинов": ("Izhevsk", "RU"),
    "Орджоникидзе": ("Vladikavkaz", "RU"), "Грозный": ("Groznyy", "RU"), "Молотов": ("Perm", "RU"),
    "Чкалов": ("Orenburg", "RU"), "Ульяновск": ("Ulyanovsk", "RU"), "Симбирск": ("Ulyanovsk", "RU"),
    "Фрунзе": ("Bishkek", "KG"), "Пишпек": ("Bishkek", "KG"), "Пржевальск": ("Karakol", "KG"), "Рыбачье": ("Balykchy", "KG"),
    "Ленинабад": ("Khujand", "TJ"), "Сталинабад": ("Dushanbe", "TJ"), "Курган-Тюбе": ("Bokhtar", "TJ"),
    "Ашхабад": ("Ashgabat", "TM"), "Красноводск": ("Tuerkmenbasy", "TM"), "Чарджоу": ("Tuerkmenabat", "TM"),
    "Чарджев": ("Tuerkmenabat", "TM"), "Ташауз": ("Dasoguz", "TM"), "Небит-Даг": ("Balkanabat", "TM"),
    "Гурьев": ("Atyrau", "KZ"), "Целиноград": ("Astana", "KZ"), "Акмолинск": ("Astana", "KZ"), "Акмола": ("Astana", "KZ"),
    "Нур-Султан": ("Astana", "KZ"), "Алма-Ата": ("Almaty", "KZ"), "Шевченко": ("Aktau", "KZ"), "Кзыл-Орда": ("Kyzylorda", "KZ"),
    "Джамбул": ("Taraz", "KZ"), "Чимкент": ("Shymkent", "KZ"), "Семипалатинск": ("Semey", "KZ"), "Усть-Каменогорск": ("Ust-Kamenogorsk", "KZ"),
    "Ленинакан": ("Gyumri", "AM"), "Кировакан": ("Vanadzor", "AM"), "Александрополь": ("Gyumri", "AM"),
    "Кировабад": ("Ganja", "AZ"), "Елизаветполь": ("Ganja", "AZ"),
    "Ворошиловград": ("Luhansk", "UA"), "Луганск": ("Luhansk", "UA"), "Днепропетровск": ("Dnipro", "UA"), "Днепр": ("Dnipro", "UA"),
    "Екатеринослав": ("Dnipro", "UA"), "Кировоград": ("Kropyvnytskyi", "UA"), "Кропивницкий": ("Kropyvnytskyi", "UA"),
    "Жданов": ("Mariupol", "UA"), "Ильичёвск": ("Chornomorsk", "UA"), "Сталино": ("Donetsk", "UA"), "Юзовка": ("Donetsk", "UA"),
    "Днепродзержинск": ("Kamyanske", "UA"), "Артёмовск": ("Bakhmut", "UA"), "Николаев": ("Mykolaiv", "UA"),
    "Владимир-Волынский": ("Volodymyr-Volynskyi", "UA"), "Станислав": ("Ivano-Frankivsk", "UA"), "Кременчуг": ("Kremenchuk", "UA"),
    "Цхинвали": ("Tskhinvali", "GE"), "Сталинири": ("Tskhinvali", "GE"), "Сухуми": ("Sokhumi", "GE"),
}
