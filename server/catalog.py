"""Каталог магазинов, продуктов и рецептов для мини-приложения «Поварёшка».

Цены заданы в рублях за одну упаковку (pack_size в unit).
Это реалистичный демо-каталог: официальных публичных API у этих сетей нет,
поэтому цены можно подменить через ExternalApiProvider или редактор в интерфейсе.
"""

from catalog_extra import EXTRA_OVERRIDES, EXTRA_PRODUCTS, EXTRA_RECIPES
from catalog_holiday import (
    HOLIDAY_PRICE_OVERRIDES,
    HOLIDAY_PRODUCTS,
    HOLIDAY_RECIPES,
    HOLIDAY_TAG_OVERRIDES,
)

STORES = [
    {"id": "pyaterochka", "name": "Пятёрочка", "emoji": "🟢", "color": "#16a34a", "bg": "#dcfce7"},
    {"id": "magnit", "name": "Магнит", "emoji": "🔴", "color": "#e11d48", "bg": "#ffe4e6"},
    {"id": "lenta", "name": "Лента", "emoji": "🔵", "color": "#1d4ed8", "bg": "#dbeafe"},
    {"id": "vkusvill", "name": "ВкусВилл", "emoji": "🌿", "color": "#047857", "bg": "#d1fae5"},
]

# base_price — цена по умолчанию за упаковку; multipliers задают сеть.
# pantry — базовые продукты, которые обычно уже есть дома (по умолчанию не считаются в чеке).
PRODUCTS = [
    # Овощи и фрукты
    {"id": "potato", "name": "Картофель", "emoji": "🥔", "unit": "г", "pack_size": 1000, "base_price": 65, "category": "Овощи"},
    {"id": "onion", "name": "Лук репчатый", "emoji": "🧅", "unit": "г", "pack_size": 1000, "base_price": 45, "category": "Овощи"},
    {"id": "carrot", "name": "Морковь", "emoji": "🥕", "unit": "г", "pack_size": 1000, "base_price": 55, "category": "Овощи"},
    {"id": "tomato", "name": "Томаты", "emoji": "🍅", "unit": "г", "pack_size": 500, "base_price": 129, "category": "Овощи"},
    {"id": "cucumber", "name": "Огурцы", "emoji": "🥒", "unit": "г", "pack_size": 500, "base_price": 109, "category": "Овощи"},
    {"id": "bell_pepper", "name": "Перец сладкий", "emoji": "🫑", "unit": "г", "pack_size": 500, "base_price": 159, "category": "Овощи"},
    {"id": "cabbage", "name": "Капуста белокочанная", "emoji": "🥬", "unit": "г", "pack_size": 1000, "base_price": 75, "category": "Овощи"},
    {"id": "beet", "name": "Свёкла", "emoji": "🫜", "unit": "г", "pack_size": 1000, "base_price": 60, "category": "Овощи"},
    {"id": "garlic", "name": "Чеснок", "emoji": "🧄", "unit": "г", "pack_size": 100, "base_price": 49, "category": "Овощи"},
    {"id": "greens", "name": "Зелень свежая", "emoji": "🌿", "unit": "г", "pack_size": 100, "base_price": 59, "category": "Овощи"},
    {"id": "lettuce", "name": "Салат айсберг", "emoji": "🥬", "unit": "г", "pack_size": 300, "base_price": 129, "category": "Овощи"},
    {"id": "avocado", "name": "Авокадо", "emoji": "🥑", "unit": "шт", "pack_size": 1, "base_price": 139, "category": "Овощи"},
    {"id": "lemon", "name": "Лимон", "emoji": "🍋", "unit": "шт", "pack_size": 1, "base_price": 69, "category": "Овощи"},
    {"id": "apple", "name": "Яблоки", "emoji": "🍎", "unit": "г", "pack_size": 1000, "base_price": 139, "category": "Фрукты"},
    {"id": "pumpkin", "name": "Тыква", "emoji": "🎃", "unit": "г", "pack_size": 1000, "base_price": 99, "category": "Овощи"},
    {"id": "zucchini", "name": "Кабачок", "emoji": "🥒", "unit": "г", "pack_size": 1000, "base_price": 119, "category": "Овощи"},
    {"id": "mushroom", "name": "Шампиньоны", "emoji": "🍄", "unit": "г", "pack_size": 300, "base_price": 149, "category": "Овощи"},
    {"id": "basil", "name": "Базилик свежий", "emoji": "🌱", "unit": "г", "pack_size": 50, "base_price": 89, "category": "Овощи"},
    {"id": "olives", "name": "Оливки", "emoji": "🫒", "unit": "г", "pack_size": 200, "base_price": 179, "category": "Бакалея"},

    # Молочное и яйца
    {"id": "milk", "name": "Молоко 3,2%", "emoji": "🥛", "unit": "мл", "pack_size": 1000, "base_price": 109, "category": "Молочное"},
    {"id": "cheese", "name": "Сыр российский", "emoji": "🧀", "unit": "г", "pack_size": 200, "base_price": 219, "category": "Молочное"},
    {"id": "parmesan", "name": "Пармезан", "emoji": "🧀", "unit": "г", "pack_size": 150, "base_price": 299, "category": "Молочное"},
    {"id": "mozzarella", "name": "Моцарелла", "emoji": "🧀", "unit": "г", "pack_size": 125, "base_price": 159, "category": "Молочное"},
    {"id": "butter", "name": "Масло сливочное 82,5%", "emoji": "🧈", "unit": "г", "pack_size": 180, "base_price": 199, "category": "Молочное"},
    {"id": "eggs", "name": "Яйца С1", "emoji": "🥚", "unit": "шт", "pack_size": 10, "base_price": 119, "category": "Молочное"},
    {"id": "sour_cream", "name": "Сметана 20%", "emoji": "🥣", "unit": "г", "pack_size": 300, "base_price": 119, "category": "Молочное"},
    {"id": "cottage_cheese", "name": "Творог 5%", "emoji": "🥣", "unit": "г", "pack_size": 300, "base_price": 149, "category": "Молочное"},
    {"id": "cream", "name": "Сливки 20%", "emoji": "🥛", "unit": "мл", "pack_size": 200, "base_price": 129, "category": "Молочное"},
    {"id": "mayo", "name": "Майонез", "emoji": "🧴", "unit": "г", "pack_size": 300, "base_price": 139, "category": "Бакалея"},

    # Мясо и рыба
    {"id": "chicken_fillet", "name": "Филе куриное", "emoji": "🍗", "unit": "г", "pack_size": 1000, "base_price": 319, "category": "Мясо и рыба"},
    {"id": "chicken_thigh", "name": "Бедро куриное", "emoji": "🍗", "unit": "г", "pack_size": 1000, "base_price": 259, "category": "Мясо и рыба"},
    {"id": "minced_beef", "name": "Фарш говяжий", "emoji": "🥩", "unit": "г", "pack_size": 500, "base_price": 349, "category": "Мясо и рыба"},
    {"id": "beef", "name": "Говядина", "emoji": "🥩", "unit": "г", "pack_size": 500, "base_price": 449, "category": "Мясо и рыба"},
    {"id": "sausage", "name": "Колбаса варёная", "emoji": "🌭", "unit": "г", "pack_size": 500, "base_price": 249, "category": "Мясо и рыба"},
    {"id": "bacon", "name": "Бекон", "emoji": "🥓", "unit": "г", "pack_size": 200, "base_price": 219, "category": "Мясо и рыба"},
    {"id": "salmon", "name": "Лосось филе", "emoji": "🐟", "unit": "г", "pack_size": 300, "base_price": 549, "category": "Мясо и рыба"},
    {"id": "cod", "name": "Треска филе", "emoji": "🐟", "unit": "г", "pack_size": 400, "base_price": 399, "category": "Мясо и рыба"},
    {"id": "canned_tuna", "name": "Тунец консервированный", "emoji": "🐟", "unit": "г", "pack_size": 185, "base_price": 159, "category": "Бакалея"},

    # Крупы, макароны, хлеб
    {"id": "pasta", "name": "Спагетти", "emoji": "🍝", "unit": "г", "pack_size": 450, "base_price": 89, "category": "Бакалея"},
    {"id": "rice", "name": "Рис длиннозёрный", "emoji": "🍚", "unit": "г", "pack_size": 900, "base_price": 139, "category": "Бакалея"},
    {"id": "buckwheat", "name": "Гречка", "emoji": "🌾", "unit": "г", "pack_size": 900, "base_price": 109, "category": "Бакалея"},
    {"id": "oats", "name": "Овсяные хлопья", "emoji": "🥣", "unit": "г", "pack_size": 500, "base_price": 79, "category": "Бакалея"},
    {"id": "flour", "name": "Мука пшеничная", "emoji": "🌾", "unit": "г", "pack_size": 1000, "base_price": 79, "category": "Бакалея", "pantry": True},
    {"id": "bread", "name": "Батон", "emoji": "🍞", "unit": "г", "pack_size": 400, "base_price": 45, "category": "Хлеб"},
    {"id": "tortilla", "name": "Лаваш тонкий", "emoji": "🫓", "unit": "г", "pack_size": 220, "base_price": 69, "category": "Хлеб"},
    {"id": "cookies", "name": "Печенье", "emoji": "🍪", "unit": "г", "pack_size": 300, "base_price": 129, "category": "Сладости"},
    {"id": "sugar", "name": "Сахар", "emoji": "🧂", "unit": "г", "pack_size": 1000, "base_price": 99, "category": "Бакалея", "pantry": True},
    {"id": "salt", "name": "Соль", "emoji": "🧂", "unit": "г", "pack_size": 1000, "base_price": 25, "category": "Бакалея", "pantry": True},
    {"id": "pepper", "name": "Перец молотый", "emoji": "🧂", "unit": "г", "pack_size": 20, "base_price": 49, "category": "Бакалея", "pantry": True},
    {"id": "baking_powder", "name": "Разрыхлитель", "emoji": "🧂", "unit": "г", "pack_size": 10, "base_price": 39, "category": "Бакалея", "pantry": True},
    {"id": "veg_oil", "name": "Масло растительное", "emoji": "🫒", "unit": "мл", "pack_size": 1000, "base_price": 139, "category": "Бакалея", "pantry": True},

    # Соусы и прочее
    {"id": "olive_oil", "name": "Масло оливковое", "emoji": "🫒", "unit": "мл", "pack_size": 250, "base_price": 299, "category": "Бакалея"},
    {"id": "tomato_paste", "name": "Томатная паста", "emoji": "🥫", "unit": "г", "pack_size": 170, "base_price": 79, "category": "Бакалея"},
    {"id": "canned_tomatoes", "name": "Томаты в банке", "emoji": "🥫", "unit": "г", "pack_size": 400, "base_price": 139, "category": "Бакалея"},
    {"id": "peas", "name": "Зелёный горошек", "emoji": "🫛", "unit": "г", "pack_size": 200, "base_price": 119, "category": "Бакалея"},
    {"id": "broth", "name": "Бульонный кубик", "emoji": "🧂", "unit": "шт", "pack_size": 2, "base_price": 39, "category": "Бакалея"},
    {"id": "soy_sauce", "name": "Соевый соус", "emoji": "🍶", "unit": "мл", "pack_size": 250, "base_price": 129, "category": "Бакалея"},
    {"id": "pesto", "name": "Соус песто", "emoji": "🌿", "unit": "г", "pack_size": 190, "base_price": 219, "category": "Бакалея"},
    {"id": "honey", "name": "Мёд", "emoji": "🍯", "unit": "г", "pack_size": 300, "base_price": 299, "category": "Сладости"},
    {"id": "jam", "name": "Варенье", "emoji": "🍓", "unit": "г", "pack_size": 300, "base_price": 179, "category": "Сладости"},
    {"id": "chocolate", "name": "Шоколад тёмный", "emoji": "🍫", "unit": "г", "pack_size": 90, "base_price": 129, "category": "Сладости"},
    {"id": "berries", "name": "Ягоды замороженные", "emoji": "🫐", "unit": "г", "pack_size": 300, "base_price": 219, "category": "Фрукты"},
    {"id": "dumplings", "name": "Пельмени", "emoji": "🥟", "unit": "г", "pack_size": 500, "base_price": 289, "category": "Заморозка"},

    # Новогодние продукты
    {"id": "herring", "name": "Селёдка слабосолёная", "emoji": "🐟", "unit": "г", "pack_size": 250, "base_price": 249, "category": "Мясо и рыба"},
    {"id": "shrimp", "name": "Креветки замороженные", "emoji": "🦐", "unit": "г", "pack_size": 500, "base_price": 499, "category": "Заморозка"},
    {"id": "crab_sticks", "name": "Крабовые палочки", "emoji": "🦀", "unit": "г", "pack_size": 200, "base_price": 179, "category": "Заморозка"},
    {"id": "turkey", "name": "Филе индейки", "emoji": "🦃", "unit": "г", "pack_size": 1000, "base_price": 449, "category": "Мясо и рыба"},
    {"id": "nuts", "name": "Орехи смесь", "emoji": "🥜", "unit": "г", "pack_size": 200, "base_price": 249, "category": "Сладости"},
    {"id": "grapes", "name": "Виноград", "emoji": "🍇", "unit": "г", "pack_size": 500, "base_price": 199, "category": "Фрукты"},
    {"id": "tangerine", "name": "Мандарины", "emoji": "🍊", "unit": "г", "pack_size": 1000, "base_price": 159, "category": "Фрукты"},
    {"id": "sparkling", "name": "Игристое вино", "emoji": "🥂", "unit": "мл", "pack_size": 750, "base_price": 699, "category": "Напитки"},

    # Продукты для ежедневных и новогодних рецептов
    *EXTRA_PRODUCTS,
    *HOLIDAY_PRODUCTS,
]

STORE_MULTIPLIERS = {
    "pyaterochka": 1.00,
    "magnit": 0.96,
    "lenta": 1.10,
    "vkusvill": 1.30,
}

# Точечные отклонения от множителя, чтобы прайсы выглядели правдоподобно.
STORE_OVERRIDES = {
    "magnit": {
        "chicken_fillet": 289, "minced_beef": 329, "cheese": 199, "eggs": 109,
        "canned_tomatoes": 119, "pasta": 75, "rice": 119, "sausage": 229,
        "herring": 229, "shrimp": 459, "tangerine": 139, "sparkling": 649,
    },
    "lenta": {
        "chicken_fillet": 279, "chicken_thigh": 229, "minced_beef": 319,
        "beef": 419, "salmon": 489, "rice": 119, "buckwheat": 95,
        "pasta": 79, "olive_oil": 259, "berries": 189, "dumplings": 259,
        "herring": 219, "shrimp": 429, "turkey": 399, "crab_sticks": 159, "sparkling": 629,
    },
    "vkusvill": {
        "avocado": 119, "salmon": 499, "berries": 199, "eggs": 149,
        "milk": 129, "cottage_cheese": 189, "sour_cream": 139, "cheese": 259,
        "greens": 79, "basil": 99, "chicken_fillet": 399, "bread": 79,
        "cookies": 169, "honey": 329, "tomato": 169, "cucumber": 139,
        "herring": 299, "shrimp": 579, "turkey": 569, "nuts": 289,
        "grapes": 249, "tangerine": 199, "sparkling": 899,
        **EXTRA_OVERRIDES["vkusvill"],
    },
}
for _sid, _ov in EXTRA_OVERRIDES.items():
    if _sid != "vkusvill":
        STORE_OVERRIDES.setdefault(_sid, {}).update(_ov)
for _sid, _ov in HOLIDAY_PRICE_OVERRIDES.items():
    STORE_OVERRIDES.setdefault(_sid, {}).update(_ov)


def build_base_prices():
    """Словарь {store_id: {product_id: price_per_pack}}."""
    result = {}
    for store in STORES:
        sid = store["id"]
        mult = STORE_MULTIPLIERS.get(sid, 1.0)
        overrides = STORE_OVERRIDES.get(sid, {})
        prices = {}
        for product in PRODUCTS:
            pid = product["id"]
            if pid in overrides:
                prices[pid] = overrides[pid]
            else:
                prices[pid] = int(round(product["base_price"] * mult))
        result[sid] = prices
    return result


BASE_PRICES = build_base_prices()
PRODUCTS_BY_ID = {p["id"]: p for p in PRODUCTS}
STORES_BY_ID = {s["id"]: s for s in STORES}

CATEGORIES = [
    {"id": "завтрак", "name": "Завтрак", "emoji": "🍳"},
    {"id": "суп", "name": "Суп", "emoji": "🍲"},
    {"id": "основное", "name": "Основное", "emoji": "🍽️"},
    {"id": "салат", "name": "Салат", "emoji": "🥗"},
    {"id": "закуска", "name": "Закуска", "emoji": "🥪"},
    {"id": "десерт", "name": "Десерт", "emoji": "🍰"},
]

# amount — в unit продукта на base_servings порций.
# rating — субъективная «вкусность» для сортировки (1..5).
# course — роль блюда в меню: main / side / dessert.
RECIPES = [
    {
        "id": "carbonara", "title": "Паста «Карбонара»", "emoji": "🍝", "category": "основное",
        "course": "main", "minutes": 20, "base_servings": 2, "rating": 4.9, "difficulty": "Средне",
        "tags": ["сытное"], "description": "Сливочная паста с беконом и пармезаном",
        "steps": ["Отварить спагетти до состояния аль денте.", "Обжарить бекон до хруста.", "Смешать яйца, сливки и тёртый пармезан.", "Соединить с горячей пастой и беконом, быстро перемешать."],
        "ingredients": [
            {"id": "pasta", "amount": 180}, {"id": "bacon", "amount": 120},
            {"id": "eggs", "amount": 2}, {"id": "parmesan", "amount": 60},
            {"id": "cream", "amount": 100}, {"id": "pepper", "amount": 2},
        ],
    },
    {
        "id": "borscht", "title": "Борщ классический", "emoji": "🍲", "category": "суп",
        "course": "main", "minutes": 60, "base_servings": 4, "rating": 4.8, "difficulty": "Средне",
        "tags": ["сытное", "детское"], "description": "Наваристый борщ со сметаной",
        "steps": ["Сварить бульон из говядины.", "Нарезать и спассеровать лук, морковь, свёклу с томатной пастой.", "Добавить картофель и капусту, варить 15 минут.", "Заправить чесноком, подавать со сметаной и зеленью."],
        "ingredients": [
            {"id": "beef", "amount": 400}, {"id": "potato", "amount": 400},
            {"id": "cabbage", "amount": 300}, {"id": "carrot", "amount": 150},
            {"id": "beet", "amount": 150}, {"id": "onion", "amount": 100},
            {"id": "tomato_paste", "amount": 40}, {"id": "veg_oil", "amount": 20},
            {"id": "sour_cream", "amount": 100}, {"id": "garlic", "amount": 15},
        ],
    },
    {
        "id": "plov", "title": "Плов с курицей", "emoji": "🍛", "category": "основное",
        "course": "main", "minutes": 45, "base_servings": 4, "rating": 4.8, "difficulty": "Средне",
        "tags": ["сытное"], "description": "Рассыпчатый рис с курицей и морковью",
        "steps": ["Обжарить курицу до румяной корочки.", "Добавить лук и морковь, жарить 5 минут.", "Всыпать промытый рис, залить водой на 2 см.", "Томить под крышкой 25 минут, добавить чеснок."],
        "ingredients": [
            {"id": "rice", "amount": 320}, {"id": "chicken_thigh", "amount": 600},
            {"id": "carrot", "amount": 200}, {"id": "onion", "amount": 150},
            {"id": "veg_oil", "amount": 40}, {"id": "garlic", "amount": 15},
        ],
    },
    {
        "id": "syrniki", "title": "Сырники", "emoji": "🥞", "category": "завтрак",
        "course": "main", "minutes": 25, "base_servings": 2, "rating": 4.7, "difficulty": "Легко",
        "tags": ["вегетарианское", "детское"], "description": "Творожные сырники со сметаной",
        "steps": ["Размять творог с яйцом и сахаром.", "Добавить муку, сформировать котлетки.", "Обжарить на сливочном масле по 3 минуты с каждой стороны.", "Подать со сметаной."],
        "ingredients": [
            {"id": "cottage_cheese", "amount": 300}, {"id": "eggs", "amount": 1},
            {"id": "flour", "amount": 60}, {"id": "sugar", "amount": 30},
            {"id": "butter", "amount": 30}, {"id": "sour_cream", "amount": 60},
        ],
    },
    {
        "id": "omelette", "title": "Омлет с сыром и томатами", "emoji": "🍳", "category": "завтрак",
        "course": "main", "minutes": 15, "base_servings": 2, "rating": 4.6, "difficulty": "Легко",
        "tags": ["быстро", "вегетарианское"], "description": "Воздушный омлет на сковороде",
        "steps": ["Взбить яйца с молоком и щепоткой соли.", "Вылить на разогретую сковороду с маслом.", "Выложить томаты и тёртый сыр.", "Накрыть крышкой на 3 минуты, посыпать зеленью."],
        "ingredients": [
            {"id": "eggs", "amount": 4}, {"id": "milk", "amount": 100},
            {"id": "cheese", "amount": 80}, {"id": "tomato", "amount": 150},
            {"id": "greens", "amount": 20}, {"id": "butter", "amount": 20},
        ],
    },
    {
        "id": "buckwheat_mince", "title": "Гречка с фаршем", "emoji": "🥘", "category": "основное",
        "course": "main", "minutes": 25, "base_servings": 2, "rating": 4.4, "difficulty": "Легко",
        "tags": ["сытное", "бюджетное"], "description": "Простой сытный обед за полчаса",
        "steps": ["Отварить гречку до готовности.", "Обжарить фарш с луком и морковью.", "Соединить с гречкой, посолить и прогреть."],
        "ingredients": [
            {"id": "buckwheat", "amount": 160}, {"id": "minced_beef", "amount": 250},
            {"id": "onion", "amount": 80}, {"id": "carrot", "amount": 80},
            {"id": "veg_oil", "amount": 20},
        ],
    },
    {
        "id": "baked_chicken", "title": "Курица в духовке с картошкой", "emoji": "🍗", "category": "основное",
        "course": "main", "minutes": 55, "base_servings": 4, "rating": 4.9, "difficulty": "Легко",
        "tags": ["сытное", "детское", "новогоднее"], "description": "Румяная курица и картофель со сметаной",
        "steps": ["Нарезать картофель дольками, лук полукольцами.", "Смешать со сметаной, чесноком и маслом.", "Выложить курицу и овощи на противень.", "Запекать при 200 °C около 40 минут."],
        "ingredients": [
            {"id": "chicken_thigh", "amount": 900}, {"id": "potato", "amount": 700},
            {"id": "onion", "amount": 150}, {"id": "garlic", "amount": 20},
            {"id": "veg_oil", "amount": 30}, {"id": "sour_cream", "amount": 100},
        ],
    },
    {
        "id": "caesar", "title": "Салат «Цезарь» с курицей", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 20, "base_servings": 2, "rating": 4.8, "difficulty": "Средне",
        "tags": ["сытное"], "description": "Хрустящий салат с курицей и пармезаном",
        "steps": ["Обжарить куриное филе, нарезать кубиками.", "Подсушить батон на сковороде до гренок.", "Смешать салат, томаты, курицу и соус с лимоном.", "Посыпать пармезаном и гренками."],
        "ingredients": [
            {"id": "chicken_fillet", "amount": 250}, {"id": "lettuce", "amount": 150},
            {"id": "parmesan", "amount": 50}, {"id": "bread", "amount": 80},
            {"id": "tomato", "amount": 100}, {"id": "mayo", "amount": 60},
            {"id": "lemon", "amount": 0.5},
        ],
    },
    {
        "id": "olivie", "title": "Салат «Оливье»", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 30, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["детское", "сытное", "новогоднее"], "description": "Классика праздничного стола",
        "steps": ["Отварить картофель, морковь и яйца.", "Нарезать все ингредиенты кубиками.", "Добавить горошек и заправить майонезом.", "Дать настояться 20 минут."],
        "ingredients": [
            {"id": "potato", "amount": 400}, {"id": "carrot", "amount": 200},
            {"id": "eggs", "amount": 4}, {"id": "cucumber", "amount": 200},
            {"id": "sausage", "amount": 250}, {"id": "peas", "amount": 200},
            {"id": "mayo", "amount": 200}, {"id": "onion", "amount": 60},
        ],
    },
    {
        "id": "pumpkin_soup", "title": "Тыквенный суп-пюре", "emoji": "🎃", "category": "суп",
        "course": "main", "minutes": 35, "base_servings": 3, "rating": 4.6, "difficulty": "Легко",
        "tags": ["вегетарианское", "детское"], "description": "Нежный крем-суп со сливками",
        "steps": ["Нарезать тыкву, картофель и лук, слегка обжарить.", "Залить водой и варить 20 минут.", "Пробить блендером до гладкости.", "Влить сливки, добавить зелень."],
        "ingredients": [
            {"id": "pumpkin", "amount": 600}, {"id": "potato", "amount": 200},
            {"id": "onion", "amount": 100}, {"id": "cream", "amount": 100},
            {"id": "butter", "amount": 30}, {"id": "greens", "amount": 15},
        ],
    },
    {
        "id": "risotto", "title": "Ризотто с грибами", "emoji": "🍚", "category": "основное",
        "course": "main", "minutes": 35, "base_servings": 2, "rating": 4.7, "difficulty": "Средне",
        "tags": ["вегетарианское"], "description": "Кремовый рис с шампиньонами и пармезаном",
        "steps": ["Обжарить лук, чеснок и грибы.", "Всыпать рис, жарить 2 минуты.", "Постепенно добавлять горячую воду, помешивая 18 минут.", "Снять с огня, смешать с маслом и пармезаном."],
        "ingredients": [
            {"id": "rice", "amount": 160}, {"id": "mushroom", "amount": 300},
            {"id": "onion", "amount": 80}, {"id": "parmesan", "amount": 60},
            {"id": "butter", "amount": 40}, {"id": "veg_oil", "amount": 20},
            {"id": "garlic", "amount": 10},
        ],
    },
    {
        "id": "lasagna", "title": "Лазанья с фаршем", "emoji": "🧆", "category": "основное",
        "course": "main", "minutes": 70, "base_servings": 4, "rating": 4.9, "difficulty": "Сложно",
        "tags": ["сытное"], "description": "Слои пасты, фарша и сырного соуса",
        "steps": ["Обжарить фарш с луком, добавить томаты, тушить 15 минут.", "Приготовить белый соус из молока, муки и масла.", "Чередовать слои пасты, фарша и соуса в форме.", "Посыпать моцареллой, запекать 35 минут при 190 °C."],
        "ingredients": [
            {"id": "pasta", "amount": 250}, {"id": "minced_beef", "amount": 400},
            {"id": "canned_tomatoes", "amount": 400}, {"id": "mozzarella", "amount": 125},
            {"id": "milk", "amount": 200}, {"id": "flour", "amount": 30},
            {"id": "butter", "amount": 30}, {"id": "onion", "amount": 100},
        ],
    },
    {
        "id": "cutlets_puree", "title": "Котлеты с картофельным пюре", "emoji": "🍖", "category": "основное",
        "course": "main", "minutes": 45, "base_servings": 3, "rating": 4.8, "difficulty": "Средне",
        "tags": ["сытное", "детское"], "description": "Домашние котлеты и пюре на молоке",
        "steps": ["Смешать фарш, лук, яйцо и размоченный батон, сформировать котлеты.", "Обжарить на масле, затем томить под крышкой 10 минут.", "Отварить картофель, размять с молоком и маслом."],
        "ingredients": [
            {"id": "minced_beef", "amount": 450}, {"id": "onion", "amount": 100},
            {"id": "eggs", "amount": 1}, {"id": "bread", "amount": 80},
            {"id": "potato", "amount": 600}, {"id": "milk", "amount": 150},
            {"id": "butter", "amount": 40}, {"id": "veg_oil", "amount": 30},
        ],
    },
    {
        "id": "dumplings", "title": "Пельмени со сметаной", "emoji": "🥟", "category": "основное",
        "course": "main", "minutes": 20, "base_servings": 3, "rating": 4.5, "difficulty": "Легко",
        "tags": ["быстро", "сытное", "бюджетное"], "description": "Быстрый ужин без лишних хлопот",
        "steps": ["Опустить пельмени в подсоленную кипящую воду.", "Варить 7–8 минут после всплытия.", "Подать со сметаной и зеленью."],
        "ingredients": [
            {"id": "dumplings", "amount": 500}, {"id": "sour_cream", "amount": 150},
            {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "avocado_toast", "title": "Тост с авокадо и яйцом", "emoji": "🥑", "category": "завтрак",
        "course": "main", "minutes": 12, "base_servings": 1, "rating": 4.6, "difficulty": "Легко",
        "tags": ["быстро", "вегетарианское"], "description": "Завтрак в кафе у себя дома",
        "steps": ["Подрумянить хлеб на сухой сковороде.", "Размять авокадо с лимонным соком.", "Сварить яйцо всмятку или пожарнить.", "Выложить на тост, посыпать зеленью."],
        "ingredients": [
            {"id": "bread", "amount": 80}, {"id": "avocado", "amount": 1},
            {"id": "eggs", "amount": 2}, {"id": "lemon", "amount": 0.25},
            {"id": "greens", "amount": 15}, {"id": "olive_oil", "amount": 10},
        ],
    },
    {
        "id": "greek_salad", "title": "Греческий салат", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 15, "base_servings": 2, "rating": 4.6, "difficulty": "Легко",
        "tags": ["быстро", "вегетарианское"], "description": "Сочные овощи, сыр и оливки",
        "steps": ["Нарезать томаты и огурцы крупными кусками.", "Добавить нарезанный сыр и оливки.", "Заправить оливковым маслом и лимоном."],
        "ingredients": [
            {"id": "tomato", "amount": 250}, {"id": "cucumber", "amount": 200},
            {"id": "cheese", "amount": 150}, {"id": "olives", "amount": 80},
            {"id": "olive_oil", "amount": 30}, {"id": "lemon", "amount": 0.5},
        ],
    },
    {
        "id": "gazpacho", "title": "Гаспачо", "emoji": "🍅", "category": "салат",
        "course": "side", "minutes": 15, "base_servings": 2, "rating": 4.3, "difficulty": "Легко",
        "tags": ["быстро", "вегетарианское"], "description": "Холодный томатный суп летом",
        "steps": ["Нарезать томаты, огурец и перец.", "Взбить блендером с чесноком и маслом.", "Протереть через сито и охладить.", "Подать с кубиками хлеба."],
        "ingredients": [
            {"id": "tomato", "amount": 500}, {"id": "cucumber", "amount": 150},
            {"id": "bell_pepper", "amount": 150}, {"id": "garlic", "amount": 10},
            {"id": "olive_oil", "amount": 20}, {"id": "bread", "amount": 60},
        ],
    },
    {
        "id": "shaurma", "title": "Домашняя шаурма", "emoji": "🌯", "category": "закуска",
        "course": "main", "minutes": 25, "base_servings": 2, "rating": 4.8, "difficulty": "Легко",
        "tags": ["сытное"], "description": "Лаваш с курицей и хрустящими овощами",
        "steps": ["Обжарить куриное филе со специями, нарезать полосками.", "Шинковать капусту, томаты и огурцы.", "Смешать с майонезом и чесноком.", "Завернуть в подогретый лаваш."],
        "ingredients": [
            {"id": "tortilla", "amount": 220}, {"id": "chicken_fillet", "amount": 300},
            {"id": "cabbage", "amount": 150}, {"id": "tomato", "amount": 100},
            {"id": "cucumber", "amount": 100}, {"id": "mayo", "amount": 50},
            {"id": "garlic", "amount": 10},
        ],
    },
    {
        "id": "cod_potato", "title": "Треска с картошкой", "emoji": "🐟", "category": "основное",
        "course": "main", "minutes": 30, "base_servings": 2, "rating": 4.5, "difficulty": "Легко",
        "tags": ["детское"], "description": "Румяная рыба и картофель на сковороде",
        "steps": ["Отварить картофель до полуготовности, обжарить до золотистого.", "Обвалять куски трески в муке.", "Обжарить рыбу по 3 минуты с каждой стороны.", "Подать с лимоном и зеленью."],
        "ingredients": [
            {"id": "cod", "amount": 400}, {"id": "potato", "amount": 400},
            {"id": "lemon", "amount": 0.5}, {"id": "flour", "amount": 30},
            {"id": "veg_oil", "amount": 30}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "salmon_veg", "title": "Лосось с овощами", "emoji": "🐟", "category": "основное",
        "course": "main", "minutes": 30, "base_servings": 2, "rating": 4.9, "difficulty": "Легко",
        "tags": ["новогоднее"], "description": "Запечённый лосось с кабачком и базиликом",
        "steps": ["Нарезать кабачок и томаты, выложить на противень.", "Сверху положить лосось, сбрызнуть маслом и лимоном.", "Запекать 18 минут при 200 °C.", "Посыпать базиликом."],
        "ingredients": [
            {"id": "salmon", "amount": 300}, {"id": "zucchini", "amount": 250},
            {"id": "tomato", "amount": 150}, {"id": "lemon", "amount": 0.5},
            {"id": "olive_oil", "amount": 20}, {"id": "basil", "amount": 15},
        ],
    },
    {
        "id": "blini", "title": "Блины на молоке", "emoji": "🥞", "category": "завтрак",
        "course": "main", "minutes": 30, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["вегетарианское", "детское"], "description": "Тонкие блины с вареньем",
        "steps": ["Смешать молоко, яйца, сахар и муку до гладкого теста.", "Добавить масло, дать постоять 15 минут.", "Выпекать блины на горячей сковороде.", "Подать с вареньем и сливочным маслом."],
        "ingredients": [
            {"id": "milk", "amount": 500}, {"id": "eggs", "amount": 2},
            {"id": "flour", "amount": 250}, {"id": "sugar", "amount": 40},
            {"id": "veg_oil", "amount": 30}, {"id": "jam", "amount": 150},
            {"id": "butter", "amount": 40},
        ],
    },
    {
        "id": "apple_pie", "title": "Яблочный пирог", "emoji": "🥧", "category": "десерт",
        "course": "dessert", "minutes": 60, "base_servings": 6, "rating": 4.9, "difficulty": "Средне",
        "tags": ["вегетарианское", "детское", "новогоднее"], "description": "Домашняя выпечка с яблоками",
        "steps": ["Замесить тесто из муки, масла, сахара, яиц и разрыхлителя.", "Выложить в форму, сверху разложить нарезанные яблоки.", "Запекать 40 минут при 180 °C."],
        "ingredients": [
            {"id": "apple", "amount": 800}, {"id": "flour", "amount": 300},
            {"id": "butter", "amount": 150}, {"id": "sugar", "amount": 150},
            {"id": "eggs", "amount": 2}, {"id": "baking_powder", "amount": 10},
        ],
    },
    {
        "id": "cheesecake", "title": "Чизкейк без выпечки", "emoji": "🍰", "category": "десерт",
        "course": "dessert", "minutes": 25, "base_servings": 6, "rating": 4.9, "difficulty": "Легко",
        "tags": ["вегетарианское", "новогоднее"], "description": "Песочная основа, творожный слой и ягоды",
        "steps": ["Измельчить печенье, смешать с растопленным маслом, утрамбовать в форму.", "Взбить творог, сливки и сахар до кремовой массы.", "Выложить на основу, украсить ягодами и убрать в холодильник на 3 часа."],
        "ingredients": [
            {"id": "cookies", "amount": 300}, {"id": "butter", "amount": 100},
            {"id": "cottage_cheese", "amount": 600}, {"id": "cream", "amount": 200},
            {"id": "sugar", "amount": 120}, {"id": "berries", "amount": 200},
        ],
    },
    {
        "id": "tomato_pasta", "title": "Паста с томатами и базиликом", "emoji": "🍝", "category": "основное",
        "course": "main", "minutes": 20, "base_servings": 2, "rating": 4.5, "difficulty": "Легко",
        "tags": ["быстро", "вегетарианское", "бюджетное"], "description": "Простая итальянская классика",
        "steps": ["Обжарить чеснок на оливковом масле.", "Добавить томаты в банке, тушить 10 минут.", "Смешать с отварной пастой и базиликом.", "Посыпать пармезаном."],
        "ingredients": [
            {"id": "pasta", "amount": 180}, {"id": "canned_tomatoes", "amount": 400},
            {"id": "garlic", "amount": 15}, {"id": "olive_oil", "amount": 30},
            {"id": "basil", "amount": 20}, {"id": "parmesan", "amount": 40},
        ],
    },
    {
        "id": "potato_gratin", "title": "Картофельная запеканка с сыром", "emoji": "🧀", "category": "основное",
        "course": "main", "minutes": 50, "base_servings": 3, "rating": 4.6, "difficulty": "Легко",
        "tags": ["сытное", "детское"], "description": "Румяная картошка под сырной корочкой",
        "steps": ["Нарезать картофель тонкими кружочками.", "Смешать яйца с молоком, добавить бекон и зелень.", "Выложить слоями в форму, посыпать сыром.", "Запекать 40 минут при 190 °C."],
        "ingredients": [
            {"id": "potato", "amount": 700}, {"id": "cheese", "amount": 150},
            {"id": "eggs", "amount": 2}, {"id": "milk", "amount": 150},
            {"id": "bacon", "amount": 100}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "chicken_soup", "title": "Куриный суп с лапшой", "emoji": "🍜", "category": "суп",
        "course": "main", "minutes": 40, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["детское", "бюджетное"], "description": "Домашний суп, который лечит всё",
        "steps": ["Сварить бульон из куриного бедра с бульонным кубиком.", "Добавить картофель, морковь и лук.", "За 5 минут до готовности всыпать спагетти.", "Посыпать зеленью."],
        "ingredients": [
            {"id": "chicken_thigh", "amount": 600}, {"id": "potato", "amount": 300},
            {"id": "carrot", "amount": 150}, {"id": "onion", "amount": 100},
            {"id": "pasta", "amount": 120}, {"id": "greens", "amount": 20},
            {"id": "broth", "amount": 2},
        ],
    },
    {
        "id": "tuna_salad", "title": "Салат с тунцом и яйцом", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 15, "base_servings": 2, "rating": 4.5, "difficulty": "Легко",
        "tags": ["быстро"], "description": "Белковый салат за 15 минут",
        "steps": ["Отварить яйца и нарезать кубиками.", "Смешать с тунцом, огурцом, томатом и салатом.", "Заправить майонезом и зеленью."],
        "ingredients": [
            {"id": "canned_tuna", "amount": 185}, {"id": "eggs", "amount": 3},
            {"id": "cucumber", "amount": 150}, {"id": "tomato", "amount": 150},
            {"id": "lettuce", "amount": 100}, {"id": "mayo", "amount": 50},
            {"id": "greens", "amount": 15},
        ],
    },
    {
        "id": "oatmeal", "title": "Овсянка с ягодами и мёдом", "emoji": "🥣", "category": "завтрак",
        "course": "main", "minutes": 10, "base_servings": 1, "rating": 4.6, "difficulty": "Легко",
        "tags": ["быстро", "вегетарианское", "бюджетное"], "description": "Тёплый полезный завтрак",
        "steps": ["Залить хлопья горячим молоком, настоять 5 минут.", "Добавить ягоды и мёд."],
        "ingredients": [
            {"id": "oats", "amount": 60}, {"id": "milk", "amount": 200},
            {"id": "berries", "amount": 80}, {"id": "honey", "amount": 25},
        ],
    },
    {
        "id": "stuffed_peppers", "title": "Фаршированные перцы", "emoji": "🫑", "category": "основное",
        "course": "main", "minutes": 65, "base_servings": 4, "rating": 4.8, "difficulty": "Средне",
        "tags": ["сытное"], "description": "Перцы с фаршем и рисом в томатном соусе",
        "steps": ["Смешать фарш с отварным рисом и луком.", "Наполнить очищенные перцы.", "Залить томатами, тушить под крышкой 40 минут.", "Посыпать сыром за 5 минут до готовности."],
        "ingredients": [
            {"id": "bell_pepper", "amount": 600}, {"id": "minced_beef", "amount": 400},
            {"id": "rice", "amount": 120}, {"id": "onion", "amount": 100},
            {"id": "canned_tomatoes", "amount": 400}, {"id": "cheese", "amount": 100},
        ],
    },
    {
        "id": "fondant", "title": "Шоколадный фондан", "emoji": "🍫", "category": "десерт",
        "course": "dessert", "minutes": 25, "base_servings": 2, "rating": 4.9, "difficulty": "Средне",
        "tags": ["вегетарианское", "новогоднее"], "description": "Кекс с жидкой шоколадной серединой",
        "steps": ["Растопить шоколад с маслом на водяной бане.", "Взбить яйца с сахаром, смешать с шоколадом и мукой.", "Разлить по формочкам, запекать 12 минут при 200 °C."],
        "ingredients": [
            {"id": "chocolate", "amount": 90}, {"id": "butter", "amount": 80},
            {"id": "eggs", "amount": 2}, {"id": "sugar", "amount": 60},
            {"id": "flour", "amount": 50},
        ],
    },
    {
        "id": "egg_breakfast", "title": "Яичница с беконом и тостом", "emoji": "🍳", "category": "завтрак",
        "course": "main", "minutes": 12, "base_servings": 1, "rating": 4.4, "difficulty": "Легко",
        "tags": ["быстро", "бюджетное"], "description": "Сытный завтрак за 12 минут",
        "steps": ["Обжарить бекон до хруста.", "Пожарнить яйца на оставшемся жире.", "Подрумянить батон, добавить томаты и сыр."],
        "ingredients": [
            {"id": "eggs", "amount": 3}, {"id": "bacon", "amount": 120},
            {"id": "bread", "amount": 120}, {"id": "tomato", "amount": 100},
            {"id": "cheese", "amount": 60},
        ],
    },
    {
        "id": "pesto_pasta", "title": "Паста с песто и томатами", "emoji": "🌿", "category": "основное",
        "course": "main", "minutes": 18, "base_servings": 2, "rating": 4.7, "difficulty": "Легко",
        "tags": ["быстро", "вегетарианское"], "description": "Ароматная паста за 18 минут",
        "steps": ["Отварить спагетти.", "Разогреть песто с парой ложек воды от пасты.", "Смешать с пастой и томатами, посыпать пармезаном."],
        "ingredients": [
            {"id": "pasta", "amount": 180}, {"id": "pesto", "amount": 100},
            {"id": "tomato", "amount": 200}, {"id": "parmesan", "amount": 40},
        ],
    },
    # === Новогодний стол ===
    {
        "id": "herring_fur_coat", "title": "Селёдка под шубой", "emoji": "🎄", "category": "закуска",
        "course": "side", "minutes": 40, "base_servings": 6, "rating": 4.9, "difficulty": "Средне",
        "tags": ["новогоднее", "детское"], "description": "Главная закуска новогоднего стола",
        "steps": ["Отварить картофель, морковь и свёклу, натереть на тёрке.", "Нарезать селёдку и лук мелкими кубиками.", "Выкладывать слоями: картофель, рыба, лук, морковь, свёкла.", "Каждый слой промазать майонезом, украсить зеленью и убрать в холод на 2 часа."],
        "ingredients": [
            {"id": "herring", "amount": 250}, {"id": "potato", "amount": 300},
            {"id": "carrot", "amount": 200}, {"id": "beet", "amount": 200},
            {"id": "eggs", "amount": 3}, {"id": "mayo", "amount": 200},
            {"id": "onion", "amount": 80}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "garlic_shrimp", "title": "Креветки в чесночном масле", "emoji": "🦐", "category": "закуска",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.9, "difficulty": "Легко",
        "tags": ["новогоднее", "быстро"], "description": "Ароматная закуска к игристому",
        "steps": ["Разморозить креветки и обсушить.", "Растопить сливочное масло с чесноком.", "Обжарить креветки по 2 минуты с каждой стороны.", "Сбрызнуть лимоном, посыпать базиликом, подать с батоном."],
        "ingredients": [
            {"id": "shrimp", "amount": 500}, {"id": "butter", "amount": 80},
            {"id": "garlic", "amount": 25}, {"id": "lemon", "amount": 0.5},
            {"id": "basil", "amount": 15}, {"id": "bread", "amount": 120},
        ],
    },
    {
        "id": "cheese_plate", "title": "Сырная тарелка с виноградом", "emoji": "🧀", "category": "закуска",
        "course": "side", "minutes": 10, "base_servings": 6, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "быстро", "вегетарианское"], "description": "Без готовки: эффектно и вкусно",
        "steps": ["Нарезать сыр ломтиками или кубиками.", "Выложить на блюдо с виноградом и орехами.", "Подать с мёдом."],
        "ingredients": [
            {"id": "cheese", "amount": 250}, {"id": "grapes", "amount": 250},
            {"id": "nuts", "amount": 100}, {"id": "honey", "amount": 60},
        ],
    },
    {
        "id": "crab_salad", "title": "Салат с крабовыми палочками", "emoji": "🦀", "category": "салат",
        "course": "side", "minutes": 20, "base_servings": 6, "rating": 4.6, "difficulty": "Легко",
        "tags": ["новогоднее"], "description": "Нежный салат с рисом и яйцом",
        "steps": ["Отварить рис и яйца, остудить.", "Нарезать крабовые палочки, огурец и яйца.", "Смешать с рисом, заправить майонезом и посыпать зеленью."],
        "ingredients": [
            {"id": "crab_sticks", "amount": 200}, {"id": "eggs", "amount": 4},
            {"id": "rice", "amount": 150}, {"id": "cucumber", "amount": 150},
            {"id": "mayo", "amount": 150}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "turkey_apples", "title": "Индейка с яблоками и медом", "emoji": "🦃", "category": "основное",
        "course": "main", "minutes": 75, "base_servings": 6, "rating": 4.9, "difficulty": "Средне",
        "tags": ["новогоднее", "сытное"], "description": "Главное горячее блюдо праздника",
        "steps": ["Натереть индейку солью, чесноком и соевым соусом.", "Выложить в форму, вокруг разложить дольки яблок.", "Смазать медом и сливочным маслом.", "Запекать 55–60 минут при 190 °C, поливая выделяющимся соком."],
        "ingredients": [
            {"id": "turkey", "amount": 1200}, {"id": "apple", "amount": 400},
            {"id": "honey", "amount": 40}, {"id": "butter", "amount": 60},
            {"id": "garlic", "amount": 20}, {"id": "soy_sauce", "amount": 30},
        ],
    },
    {
        "id": "beef_roast", "title": "Запечённая говядина с овощами", "emoji": "🥩", "category": "основное",
        "course": "main", "minutes": 90, "base_servings": 6, "rating": 4.8, "difficulty": "Средне",
        "tags": ["новогоднее", "сытное"], "description": "Праздничный roast на всю компанию",
        "steps": ["Обжарить кусок говядины со всех сторон до корочки.", "Выложить на противень с картофелем, морковью и луком.", "Смазать сметаной с чесноком.", "Запекать при 180 °C около 70 минут, дать отдохнуть 10 минут перед нарезкой."],
        "ingredients": [
            {"id": "beef", "amount": 800}, {"id": "potato", "amount": 900},
            {"id": "carrot", "amount": 200}, {"id": "onion", "amount": 200},
            {"id": "sour_cream", "amount": 150}, {"id": "garlic", "amount": 20},
            {"id": "veg_oil", "amount": 30},
        ],
    },
    {
        "id": "tangerine_cake", "title": "Шоколадный торт с мандаринами", "emoji": "🍊", "category": "десерт",
        "course": "dessert", "minutes": 55, "base_servings": 8, "rating": 5.0, "difficulty": "Средне",
        "tags": ["новогоднее", "вегетарианское"], "description": "Аромат Нового года в одном кусочке",
        "steps": ["Взбить яйца с сахаром, добавить растопленный шоколад и масло.", "Всыпать муку, выпечь корж 30 минут при 180 °C.", "Взбить сливки, смазать остывший корж.", "Украсить дольками мандарина и тёртым шоколадом."],
        "ingredients": [
            {"id": "chocolate", "amount": 180}, {"id": "butter", "amount": 150},
            {"id": "eggs", "amount": 3}, {"id": "sugar", "amount": 150},
            {"id": "flour", "amount": 150}, {"id": "tangerine", "amount": 300},
            {"id": "cream", "amount": 200},
        ],
    },
    {
        "id": "citrus_mimosa", "title": "Мимоза с мандарином", "emoji": "🥂", "category": "закуска",
        "course": "drink", "minutes": 5, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "быстро", "вегетарианское"], "description": "Праздничный тост за 5 минут",
        "steps": ["Охладить игристое и сок мандарина.", "Наполнить бокалы наполовину игристым.", "Долить мандариновый сок, украсить долькой."],
        "ingredients": [
            {"id": "sparkling", "amount": 750}, {"id": "tangerine", "amount": 300},
        ],
    },
    *EXTRA_RECIPES,
    *HOLIDAY_RECIPES,
]

for _recipe in RECIPES:
    _tag_override = HOLIDAY_TAG_OVERRIDES.get(_recipe["id"])
    if _tag_override:
        _tags = list(_recipe["tags"])
        for _tag in _tag_override.get("remove", []):
            if _tag in _tags:
                _tags.remove(_tag)
        for _tag in _tag_override.get("add", []):
            if _tag not in _tags:
                _tags.append(_tag)
        _recipe["tags"] = _tags

RECIPES_BY_ID = {r["id"]: r for r in RECIPES}
