"""Новогодний акцент: салаты и закуски, разделение салатов по майонезу.

Теги:
  "майонез"       — салат/закуска с майонезной заправкой,
  "без-майонеза"  — заправка на сметане, масле, соке или без неё.
"""

# Продукт для простых праздничных закусок, которого нет в базовом каталоге.
HOLIDAY_PRODUCTS = [
    {"id": "tartlet_shells", "name": "Тарталетки готовые", "emoji": "🥧",
     "unit": "шт", "pack_size": 12, "base_price": 139, "category": "Хлеб"},
]

HOLIDAY_PRICE_OVERRIDES = {
    "pyaterochka": {"tartlet_shells": 139},
    "magnit": {"tartlet_shells": 129},
    "lenta": {"tartlet_shells": 149},
    "vkusvill": {"tartlet_shells": 179},
}

# Праздничные теги для уже существующих блюд.
# Убираем «выёб0ны» (лосось, креветки, мидии, утка, баранина, авокадо и т.п.)
# и добавляем простые, доступные блюда, которые реально ставят на новогодний стол.
# Исключаем из новогоднего набора дорогие/экзотические блюда.
NO_HOLIDAY_IDS = {
    "garlic_shrimp_pasta", "salmon_cream_pasta", "salmon_pesto_pasta",
    "salmon_risotto", "salmon_lasagna", "salmon_canape", "salmon_cucumber_bites",
    "salmon_veg", "garlic_shrimp", "shrimp_cocktail", "shrimp_coconut_curry",
    "caesar_shrimp", "avocado_shrimp_salad", "shrimp_mandarin_salad",
    "squid_garlic", "stuffed_squid", "mussels_cream", "lamb_roast",
    "beef_roast", "steak_pesto", "duck_orange", "turkey_apples",
    "turkey_roll", "meat_roll", "beef_tangerine_salad", "feta_pumpkin_salad",
    "warm_mushroom_salad", "citrus_mimosa", "cheese_plate", "caprese_tangerine",
}

_RAW_TAG_OVERRIDES = {
    # Простые и недорогие классические блюда на праздничный стол.
    "dumplings": {"add": ["новогоднее"]},
    "cutlets_puree": {"add": ["новогоднее"]},
    "potato_gratin": {"add": ["новогоднее"]},
    "ham_toast": {"add": ["новогоднее"]},
    "cheese_sticks": {"add": ["новогоднее"]},
    "medovik": {"add": ["новогоднее"]},
    "apple_pie": {"add": ["новогоднее"]},
    "apple_strudel": {"add": ["новогоднее"]},
    "chocolate_muffins": {"add": ["новогоднее"]},
    "oreo_cheesecake": {"add": ["новогоднее"]},
    "cabbage_apple_salad": {"add": ["новогоднее", "без-майонеза"]},
    "tuna_salad": {"add": ["новогоднее", "майонез"]},
    "chicken_corn_salad": {"add": ["новогоднее", "майонез"]},
    "greek_salad": {"add": ["новогоднее", "без-майонеза"]},

    "olivie": {"add": ["майонез"]},
    "olivie_turkey": {"add": ["майонез"]},
    "crab_salad": {"add": ["майонез"]},
    "tuna_salad": {"add": ["майонез"]},
    "caesar": {"add": ["майонез"]},
    "caesar_shrimp": {"add": ["майонез"]},
    "cobb_salad": {"add": ["майонез"]},
    "chicken_pineapple_salad": {"add": ["майонез"]},
    "chicken_corn_salad": {"add": ["майонез"]},
    "herring_fur_coat": {"add": ["майонез"]},
    "deviled_eggs": {"add": ["майонез"]},

    "vinegrett_herring": {"add": ["без-майонеза"]},
    "avocado_shrimp_salad": {"add": ["без-майонеза"]},
    "feta_pumpkin_salad": {"add": ["без-майонеза"]},
    "beef_tangerine_salad": {"add": ["без-майонеза"]},
    "greek_salad": {"add": ["без-майонеза"]},
    "nicoise": {"add": ["без-майонеза"]},
    "cabbage_apple_salad": {"add": ["без-майонеза"]},
    "caprese": {"add": ["без-майонеза"]},
    "gazpacho": {"add": ["без-майонеза"]},
    "bruschetta": {"add": ["без-майонеза"]},
    "salmon_canape": {"add": ["без-майонеза"]},
    "baked_cheese_cranberry": {"add": ["без-майонеза"]},
    "cheese_plate": {"add": ["без-майонеза"]},
    "garlic_shrimp": {"add": ["без-майонеза"]},
    "squid_garlic": {"add": ["без-майонеза"]},
    "mussels_cream": {"add": ["без-майонеза"]},
    "shrimp_coconut_curry": {"add": ["без-майонеза"]},
}

# Объединяем повторяющиеся ключи, чтобы remove и add не перетирали друг друга.
HOLIDAY_TAG_OVERRIDES = {}
for _rid, _ov in _RAW_TAG_OVERRIDES.items():
    _merged = HOLIDAY_TAG_OVERRIDES.setdefault(_rid, {"remove": [], "add": []})
    for _t in _ov.get("remove", []):
        if _t not in _merged["remove"]:
            _merged["remove"].append(_t)
    for _t in _ov.get("add", []):
        if _t not in _merged["add"]:
            _merged["add"].append(_t)
for _rid in NO_HOLIDAY_IDS:
    _merged = HOLIDAY_TAG_OVERRIDES.setdefault(_rid, {"remove": [], "add": []})
    if "новогоднее" not in _merged["remove"]:
        _merged["remove"].append("новогоднее")

HOLIDAY_RECIPES = [
    # --- Салаты с майонезом ---
    {
        "id": "mimosa_salad", "title": "Салат «Мимоза» с тунцом", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 25, "base_servings": 4, "rating": 4.9, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "детское"],
        "description": "Слоёный классический салат с нежным тунцом — нарядный и сытный",
        "steps": [
            "Отварить картофель, морковь и яйца, остудить и натереть на тёрке.",
            "Размять тунец вилкой, смешать с частью майонеза.",
            "Выкладывать слоями: картофель, рыба, морковь, яичный белок, желток, смазывая майонезом.",
            "Убрать в холод на 30 минут, украсить зеленью.",
        ],
        "ingredients": [
            {"id": "canned_tuna", "amount": 185}, {"id": "potato", "amount": 300},
            {"id": "carrot", "amount": 200}, {"id": "eggs", "amount": 4},
            {"id": "mayo", "amount": 150}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "crab_mayo_salad", "title": "Салат «Крабовый» с кукурузой и яйцом", "emoji": "🦀", "category": "салат",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро"],
        "description": "Яркий, хрустящий салат, который исчезает со стола первым",
        "steps": [
            "Отварить яйца и рис, остудить.",
            "Нарезать крабовые палочки и огурцы кубиками.",
            "Смешать с кукурузой, рисом и яйцами, заправить майонезом.",
            "Посыпать зеленью и подать охлаждённым.",
        ],
        "ingredients": [
            {"id": "crab_sticks", "amount": 200}, {"id": "corn", "amount": 150},
            {"id": "eggs", "amount": 3}, {"id": "cucumber", "amount": 150},
            {"id": "rice", "amount": 100}, {"id": "mayo", "amount": 120},
            {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "herring_apple_salad", "title": "Салат с селёдкой, яблоком и майонезом", "emoji": "🐟", "category": "салат",
        "course": "side", "minutes": 20, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез"],
        "description": "Солёная селёдка, сладкое яблоко и сливочная заправка — классика с характером",
        "steps": [
            "Нарезать селёдку, яблоко, картофель и яйца кубиками.",
            "Добавить мелко нарезанный лук и немного тёртой моркови.",
            "Заправить майонезом с щепоткой перца, аккуратно перемешать.",
            "Охладить и украсить зеленью.",
        ],
        "ingredients": [
            {"id": "herring", "amount": 200}, {"id": "apple", "amount": 200},
            {"id": "potato", "amount": 250}, {"id": "eggs", "amount": 3},
            {"id": "carrot", "amount": 120}, {"id": "onion", "amount": 60},
            {"id": "mayo", "amount": 120}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "mushroom_chicken_mayo", "title": "Тёплый салат с курицей и шампиньонами под майонезом", "emoji": "🍄", "category": "салат",
        "course": "side", "minutes": 25, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез"],
        "description": "Сытный тёплый салат с румяными грибами и нежной курицей",
        "steps": [
            "Обжарить нарезанные шампиньоны с луком до золотистого цвета.",
            "Отварить куриное филе, разобрать на волокна.",
            "Смешать курицу, грибы, тёртый сыр и яйца.",
            "Заправить майонезом, подавать тёплым с зеленью.",
        ],
        "ingredients": [
            {"id": "chicken_fillet", "amount": 300}, {"id": "mushroom", "amount": 300},
            {"id": "onion", "amount": 100}, {"id": "cheese", "amount": 120},
            {"id": "eggs", "amount": 3}, {"id": "mayo", "amount": 120},
            {"id": "veg_oil", "amount": 20}, {"id": "greens", "amount": 20},
        ],
    },

    # --- Салаты без майонеза ---
    {
        "id": "beet_nuts_salad", "title": "Салат из свёклы с орехами и клюквой", "emoji": "🫜", "category": "салат",
        "course": "side", "minutes": 30, "base_servings": 4, "rating": 4.9, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "вегетарианское"],
        "description": "Яркий рубиновый салат с хрустом орехов и кислинкой клюквы",
        "steps": [
            "Отварить свёклу до мягкости, остудить и нарезать соломкой.",
            "Подсушить орехи на сухой сковороде и крупно порубить.",
            "Смешать свёклу, клюкву и орехи.",
            "Заправить оливковым маслом с лимонным соком, посолить.",
        ],
        "ingredients": [
            {"id": "beet", "amount": 400}, {"id": "nuts", "amount": 80},
            {"id": "cranberry", "amount": 80}, {"id": "olive_oil", "amount": 30},
            {"id": "lemon", "amount": 1}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "orange_cabbage_salad", "title": "Салат из капусты с апельсином и клюквой", "emoji": "🍊", "category": "салат",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро", "вегетарианское"],
        "description": "Свежий зимний салат, который освежает после горячего",
        "steps": [
            "Тонко нашинковать капусту, слегка помять с щепоткой соли.",
            "Нарезать апельсин дольками, убрав косточки.",
            "Добавить клюкву и рубленые орехи.",
            "Полить оливковым маслом и соком лайма, перемешать.",
        ],
        "ingredients": [
            {"id": "cabbage", "amount": 400}, {"id": "orange", "amount": 2},
            {"id": "cranberry", "amount": 60}, {"id": "nuts", "amount": 60},
            {"id": "olive_oil", "amount": 30}, {"id": "lime", "amount": 1},
        ],
    },
    {
        "id": "shrimp_mandarin_salad", "title": "Салат с креветками, авокадо и мандарином", "emoji": "🍤", "category": "салат",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.9, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро"],
        "description": "Праздничный салат с нежными креветками и цитрусовой свежестью",
        "steps": [
            "Отварить креветки 2–3 минуты, очистить и остудить.",
            "Нарезать авокадо и мандарин дольками, листья айсберга порвать руками.",
            "Смешать с креветками, заправить оливковым маслом и соком лайма.",
            "Подавать сразу, украсив зеленью.",
        ],
        "ingredients": [
            {"id": "shrimp", "amount": 300}, {"id": "avocado", "amount": 2},
            {"id": "tangerine", "amount": 300}, {"id": "lettuce", "amount": 200},
            {"id": "olive_oil", "amount": 30}, {"id": "lime", "amount": 1},
            {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "caprese_tangerine", "title": "Капрезе с мандарином и базиликом", "emoji": "🍅", "category": "салат",
        "course": "side", "minutes": 10, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро", "вегетарианское"],
        "description": "Итальянская классика с новогодним цитрусовым акцентом",
        "steps": [
            "Нарезать томаты и моцареллу кружочками.",
            "Выложить на блюдо вперемешку с дольками мандарина.",
            "Добавить листья базилика, полить оливковым маслом.",
            "Приправить перцем и подать сразу.",
        ],
        "ingredients": [
            {"id": "tomato", "amount": 300}, {"id": "mozzarella", "amount": 250},
            {"id": "tangerine", "amount": 250}, {"id": "basil", "amount": 30},
            {"id": "olive_oil", "amount": 30},
        ],
    },
    {
        "id": "herring_beet_salad", "title": "Салат с селёдкой и свёклой", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 20, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза"],
        "description": "Лёгкий вариант любимой «шубы» — без майонеза, со сметаной и хрустом яблока",
        "steps": [
            "Отварить свёклу и яйца, остудить, нарезать кубиками.",
            "Нарезать селёдку и яблоко, добавить мелкий лук.",
            "Заправить сметаной с лимонным соком и щепоткой перца.",
            "Дать настояться 10 минут и посыпать зеленью.",
        ],
        "ingredients": [
            {"id": "herring", "amount": 200}, {"id": "beet", "amount": 250},
            {"id": "apple", "amount": 150}, {"id": "eggs", "amount": 3},
            {"id": "onion", "amount": 60}, {"id": "sour_cream", "amount": 150},
            {"id": "lemon", "amount": 1}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "warm_mushroom_salad", "title": "Тёплый салат с шампиньонами и брокколи", "emoji": "🥦", "category": "салат",
        "course": "side", "minutes": 20, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "вегетарианское"],
        "description": "Румяные грибы, хрустящая брокколи и оливки с тёплым сыром",
        "steps": [
            "Отварить брокколи 3 минуты, обсушить.",
            "Обжарить шампиньоны с чесноком на оливковом масле.",
            "Смешать с брокколи и оливками, посыпать тёртым пармезаном.",
            "Подавать тёплым, пока сыр не расплавился.",
        ],
        "ingredients": [
            {"id": "mushroom", "amount": 300}, {"id": "broccoli", "amount": 300},
            {"id": "olives", "amount": 100}, {"id": "parmesan", "amount": 80},
            {"id": "garlic", "amount": 20}, {"id": "olive_oil", "amount": 30},
        ],
    },

    # --- Закуски ---
    {
        "id": "meat_roll", "title": "Мясной рулет с яйцом и зеленью", "emoji": "🍖", "category": "закуска",
        "course": "side", "minutes": 60, "base_servings": 6, "rating": 4.9, "difficulty": "Средне",
        "tags": ["новогоднее", "без-майонеза", "сытное"],
        "description": "Нарезка, которая выглядит празднично и отлично сочетается с салатами",
        "steps": [
            "Отбить говядину в тонкий пласт, посолить и поперчить.",
            "Выложить сверху полоски бекона, рубленые яйца, зелень и чеснок.",
            "Свернуть плотным рулетом, перевязать нитью и обжарить со всех сторон.",
            "Запечь при 180 °C ~45 минут, остудить и нарезать кружочками.",
        ],
        "ingredients": [
            {"id": "beef", "amount": 500}, {"id": "bacon", "amount": 150},
            {"id": "eggs", "amount": 3}, {"id": "greens", "amount": 50},
            {"id": "garlic", "amount": 20}, {"id": "veg_oil", "amount": 30},
        ],
    },
    {
        "id": "salmon_cucumber_bites", "title": "Огуречные лодочки с лососем и сливочным сыром", "emoji": "🥒", "category": "закуска",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.9, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро"],
        "description": "Свежая, изящная закуска для первого тоста",
        "steps": [
            "Нарезать огурцы вдоль на лодочки, вынуть середину чайной ложкой.",
            "Смешать сливочный сыр с рубленой зеленью и лимонным соком.",
            "Наполнить лодочки сырным кремом.",
            "Сверху выложить кубики лосося и подать охлаждёнными.",
        ],
        "ingredients": [
            {"id": "cucumber", "amount": 400}, {"id": "salmon", "amount": 200},
            {"id": "cream_cheese", "amount": 180}, {"id": "greens", "amount": 30},
            {"id": "lemon", "amount": 1},
        ],
    },
    {
        "id": "lavash_roll", "title": "Рулетики из лаваша с сыром и зеленью", "emoji": "🌯", "category": "закуска",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро", "вегетарианское", "детское"],
        "description": "Аккуратные рулетики, которые удобно брать руками",
        "steps": [
            "Смешать тёртый сыр, сливочный сыр, зелень и чеснок.",
            "Тонко намазать на лист лаваша, оставив края свободными.",
            "Свернуть плотным рулетом и убрать в холод на 15 минут.",
            "Нарезать кружочками ~2 см и выложить на блюдо.",
        ],
        "ingredients": [
            {"id": "tortilla", "amount": 220}, {"id": "cheese", "amount": 150},
            {"id": "cream_cheese", "amount": 100}, {"id": "greens", "amount": 60},
            {"id": "garlic", "amount": 15},
        ],
    },
    {
        "id": "stuffed_tomatoes", "title": "Фаршированные томаты с сыром и чесноком", "emoji": "🍅", "category": "закуска",
        "course": "side", "minutes": 25, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "вегетарианское"],
        "description": "Румяные томаты с расплавленным сыром — горячая закуска к столу",
        "steps": [
            "Срезать верхушки томатов и аккуратно вынуть мякоть.",
            "Смешать мякоть с тёртым сыром, майонезом и чесноком.",
            "Наполнить томаты начинкой и выложить на противень.",
            "Запекать при 190 °C 12–15 минут до румяной корочки.",
        ],
        "ingredients": [
            {"id": "tomato", "amount": 600}, {"id": "cheese", "amount": 150},
            {"id": "mayo", "amount": 80}, {"id": "garlic", "amount": 20},
            {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "cheese_balls", "title": "Сырные шарики с орехами и клюквой", "emoji": "🧀", "category": "закуска",
        "course": "side", "minutes": 20, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро", "вегетарианское"],
        "description": "Маленькие шарики с нежной серединкой и хрустящей ореховой корочкой",
        "steps": [
            "Натереть сыр, смешать со сливочным сыром и майонезом до однородности.",
            "Сформировать шарики размером с грецкий орех.",
            "Обвалять в рубленых орехах с клюквой.",
            "Охладить 20 минут перед подачей.",
        ],
        "ingredients": [
            {"id": "cheese", "amount": 200}, {"id": "cream_cheese", "amount": 150},
            {"id": "mayo", "amount": 60}, {"id": "nuts", "amount": 100},
            {"id": "cranberry", "amount": 50},
        ],
    },
    {
        "id": "shrimp_cocktail", "title": "Креветочный коктейль с лаймом", "emoji": "🍤", "category": "закуска",
        "course": "side", "minutes": 10, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро"],
        "description": "Подаётся в бокалах — легко, нарядно и очень по-праздничному",
        "steps": [
            "Отварить креветки, очистить и охладить.",
            "Смешать сметану с томатной пастой и соком лайма.",
            "Выложить листья айсберга в бокалы, сверху креветки и соус.",
            "Украсить зеленью и долькой лайма.",
        ],
        "ingredients": [
            {"id": "shrimp", "amount": 300}, {"id": "sour_cream", "amount": 150},
            {"id": "tomato_paste", "amount": 30}, {"id": "lime", "amount": 1},
            {"id": "lettuce", "amount": 150}, {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "turkey_roll", "title": "Рулет из индейки с клюквой и орехами", "emoji": "🦃", "category": "закуска",
        "course": "side", "minutes": 55, "base_servings": 6, "rating": 4.9, "difficulty": "Средне",
        "tags": ["новогоднее", "без-майонеза", "сытное"],
        "description": "Нежная индейка с кисло-сладкой клюквой — красивая нарезка для стола",
        "steps": [
            "Отбить филе индейки в пласт, посолить и смазать чесноком.",
            "Посыпать рублеными орехами, клюквой и зеленью.",
            "Свернуть рулетом, обернуть беконом и запекать при 180 °C ~45 минут.",
            "Остудить и нарезать тонкими ломтиками.",
        ],
        "ingredients": [
            {"id": "turkey", "amount": 600}, {"id": "cranberry", "amount": 100},
            {"id": "nuts", "amount": 80}, {"id": "bacon", "amount": 150},
            {"id": "garlic", "amount": 20}, {"id": "greens", "amount": 40},
        ],
    },

    # --- Простые и бюджетные праздничные блюда «как у всех» ---

    # Салаты с майонезом
    {
        "id": "salat_herring_potato", "title": "Салат с селёдкой и картошкой", "emoji": "🐟", "category": "салат",
        "course": "side", "minutes": 20, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "детское"],
        "description": "Самый простой и любимый новогодний салат из доступных продуктов",
        "steps": [
            "Отварить картофель и яйца, остудить и нарезать кубиками.",
            "Нарезать селёдку и лук мелкими кубиками, морковь натереть.",
            "Смешать всё, заправить майонезом и щепоткой перца.",
            "Дать настояться 15 минут и посыпать зеленью.",
        ],
        "ingredients": [
            {"id": "herring", "amount": 200}, {"id": "potato", "amount": 350},
            {"id": "eggs", "amount": 3}, {"id": "onion", "amount": 80},
            {"id": "carrot", "amount": 120}, {"id": "mayo", "amount": 120},
        ],
    },
    {
        "id": "salat_kapusta_mayo", "title": "Салат из капусты с морковью под майонезом", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 10, "base_servings": 4, "rating": 4.5, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро", "вегетарианское"],
        "description": "Бюджетный салат за 10 минут, который всегда к месту на столе",
        "steps": [
            "Тонко нашинковать капусту, натереть морковь, мелко нарезать лук.",
            "Слегка помять овощи с щепоткой соли, чтобы пустили сок.",
            "Заправить майонезом, перемешать и охладить.",
        ],
        "ingredients": [
            {"id": "cabbage", "amount": 500}, {"id": "carrot", "amount": 200},
            {"id": "onion", "amount": 80}, {"id": "mayo", "amount": 100},
        ],
    },
    {
        "id": "salat_zimniy", "title": "Зимний салат с яблоком и сыром", "emoji": "🍎", "category": "салат",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.6, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро", "вегетарианское"],
        "description": "Хрустящий, свежий и очень недорогой салат из яблок, сыра и яиц",
        "steps": [
            "Нарезать яблоки и сыр кубиками, отварные яйца порубить.",
            "Добавить мелко нарезанный лук.",
            "Заправить майонезом, аккуратно перемешать и подать охлаждённым.",
        ],
        "ingredients": [
            {"id": "apple", "amount": 250}, {"id": "cheese", "amount": 150},
            {"id": "eggs", "amount": 3}, {"id": "onion", "amount": 60},
            {"id": "mayo", "amount": 100},
        ],
    },
    {
        "id": "salat_makarony", "title": "Салат с макаронами и колбасой", "emoji": "🍝", "category": "салат",
        "course": "side", "minutes": 20, "base_servings": 4, "rating": 4.5, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "детское"],
        "description": "Сытный народный салат, который кормит всю семью без лишних затрат",
        "steps": [
            "Отварить макароны до готовности и откинуть на дуршлаг.",
            "Нарезать колбасу, огурцы и отварные яйца кубиками.",
            "Смешать с макаронами, заправить майонезом, посолить и поперчить.",
        ],
        "ingredients": [
            {"id": "pasta", "amount": 200}, {"id": "sausage", "amount": 180},
            {"id": "eggs", "amount": 3}, {"id": "cucumber", "amount": 150},
            {"id": "mayo", "amount": 120},
        ],
    },

    # Салаты без майонеза
    {
        "id": "vinegrett_prostoy", "title": "Винегрет простой", "emoji": "🥗", "category": "салат",
        "course": "side", "minutes": 30, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "вегетарианское"],
        "description": "Классический винегрет на растительном масле — дёшево и по-домашнему",
        "steps": [
            "Отварить картофель, морковь и свёклу, остудить и нарезать кубиками.",
            "Добавить нарезанную капусту и лук.",
            "Заправить растительным маслом, посолить и перемешать.",
        ],
        "ingredients": [
            {"id": "potato", "amount": 300}, {"id": "beet", "amount": 250},
            {"id": "carrot", "amount": 200}, {"id": "cabbage", "amount": 150},
            {"id": "onion", "amount": 80}, {"id": "veg_oil", "amount": 30},
        ],
    },
    {
        "id": "salat_morkov_smetana", "title": "Морковный салат со сметаной и чесноком", "emoji": "🥕", "category": "салат",
        "course": "side", "minutes": 10, "base_servings": 4, "rating": 4.5, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро", "вегетарианское"],
        "description": "Яркий и лёгкий салат из моркови — готовится за 10 минут",
        "steps": [
            "Натереть морковь на мелкой тёрке, добавить рубленый чеснок.",
            "Заправить сметаной, посолить и перемешать.",
            "Посыпать рублеными орехами перед подачей.",
        ],
        "ingredients": [
            {"id": "carrot", "amount": 400}, {"id": "sour_cream", "amount": 120},
            {"id": "garlic", "amount": 20}, {"id": "nuts", "amount": 50},
        ],
    },
    {
        "id": "salat_beet_cheese", "title": "Салат из свёклы с сыром и чесноком", "emoji": "🫜", "category": "салат",
        "course": "side", "minutes": 25, "base_servings": 4, "rating": 4.6, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "вегетарианское"],
        "description": "Тёплая свёкла с сыром и чесноком — простой салат со вкусом праздника",
        "steps": [
            "Отварить свёклу, остудить и натереть на крупной тёрке.",
            "Натереть сыр, добавить чеснок и сметану.",
            "Перемешать, посолить и посыпать орехами.",
        ],
        "ingredients": [
            {"id": "beet", "amount": 350}, {"id": "cheese", "amount": 150},
            {"id": "garlic", "amount": 20}, {"id": "sour_cream", "amount": 100},
            {"id": "nuts", "amount": 50},
        ],
    },
    {
        "id": "salat_s_peas", "title": "Салат с зелёным горошком и яйцом", "emoji": "🫛", "category": "салат",
        "course": "side", "minutes": 12, "base_servings": 4, "rating": 4.5, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро", "вегетарианское"],
        "description": "Свежий бюджетный салат со сметаной — красиво и быстро",
        "steps": [
            "Отварить яйца и нарезать кубиками вместе с огурцами и сыром.",
            "Добавить зелёный горошек.",
            "Заправить сметаной, посолить и перемешать.",
        ],
        "ingredients": [
            {"id": "peas", "amount": 200}, {"id": "eggs", "amount": 4},
            {"id": "cucumber", "amount": 150}, {"id": "cheese", "amount": 100},
            {"id": "sour_cream", "amount": 120},
        ],
    },

    # Простые закуски
    {
        "id": "tartlets_cheese", "title": "Тарталетки с сыром и яйцом", "emoji": "🥧", "category": "закуска",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро", "вегетарианское", "детское"],
        "description": "Готовые тарталетки с сырной начинкой — классика новогоднего стола",
        "steps": [
            "Отварить яйца и мелко порубить.",
            "Натереть сыр, смешать с яйцами и майонезом до однородности.",
            "Наполнить тарталетки начинкой и украсить зеленью.",
        ],
        "ingredients": [
            {"id": "tartlet_shells", "amount": 12}, {"id": "cheese", "amount": 150},
            {"id": "eggs", "amount": 3}, {"id": "mayo", "amount": 80},
            {"id": "greens", "amount": 20},
        ],
    },
    {
        "id": "tartlets_sausage", "title": "Тарталетки с колбасой и сыром", "emoji": "🥧", "category": "закуска",
        "course": "side", "minutes": 15, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро", "детское"],
        "description": "Сытные тарталетки из доступных продуктов — делаются за 15 минут",
        "steps": [
            "Мелко нарезать колбасу и отварные яйца.",
            "Натереть сыр, добавить майонез и перемешать.",
            "Разложить начинку по тарталеткам и подать к столу.",
        ],
        "ingredients": [
            {"id": "tartlet_shells", "amount": 12}, {"id": "sausage", "amount": 150},
            {"id": "cheese", "amount": 120}, {"id": "eggs", "amount": 2},
            {"id": "mayo", "amount": 90},
        ],
    },
    {
        "id": "lavash_roll_ham", "title": "Рулетики из лаваша с ветчиной и сыром", "emoji": "🌯", "category": "закуска",
        "course": "side", "minutes": 12, "base_servings": 4, "rating": 4.7, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро", "детское"],
        "description": "Один из самых простых и быстрых новогодних рулетиков",
        "steps": [
            "Намазать лаваш тонким слоем майонеза.",
            "Выложить ломтики ветчины и посыпать тёртым сыром с зеленью.",
            "Свернуть плотным рулетом, охладить 10 минут и нарезать кружочками.",
        ],
        "ingredients": [
            {"id": "tortilla", "amount": 220}, {"id": "ham", "amount": 150},
            {"id": "cheese", "amount": 150}, {"id": "mayo", "amount": 80},
            {"id": "greens", "amount": 40},
        ],
    },
    {
        "id": "butterbrod_sausage", "title": "Бутерброды с колбасой и сыром", "emoji": "🥪", "category": "закуска",
        "course": "side", "minutes": 5, "base_servings": 4, "rating": 4.4, "difficulty": "Легко",
        "tags": ["новогоднее", "майонез", "быстро", "детское"],
        "description": "Простые бутерброды, которые любят и взрослые, и дети",
        "steps": [
            "Нарезать батон ломтиками, слегка подсушить при желании.",
            "Выложить ломтики колбасы и сыра, добавить немного майонеза.",
            "Украсить зеленью и выложить на блюдо.",
        ],
        "ingredients": [
            {"id": "bread", "amount": 400}, {"id": "sausage", "amount": 200},
            {"id": "cheese", "amount": 150}, {"id": "mayo", "amount": 60},
        ],
    },
    {
        "id": "butterbrod_herring", "title": "Бутерброды с селёдкой и луком", "emoji": "🥪", "category": "закуска",
        "course": "side", "minutes": 5, "base_servings": 4, "rating": 4.6, "difficulty": "Легко",
        "tags": ["новогоднее", "без-майонеза", "быстро"],
        "description": "Классический праздничный бутерброд к первому тосту",
        "steps": [
            "Намазать ломтики хлеба сливочным маслом.",
            "Выложить кусочки селёдки и тонкие кольца лука.",
            "Посыпать рубленой зеленью.",
        ],
        "ingredients": [
            {"id": "bread", "amount": 400}, {"id": "herring", "amount": 150},
            {"id": "butter", "amount": 60}, {"id": "onion", "amount": 80},
        ],
    },

    # Простое горячее
    {
        "id": "golubtsy", "title": "Голубцы с мясом и рисом", "emoji": "🥬", "category": "основное",
        "course": "main", "minutes": 70, "base_servings": 4, "rating": 4.8, "difficulty": "Средне",
        "tags": ["новогоднее", "сытное"],
        "description": "Домашние голубцы в томатно-сметанном соусе — сытно и по-народному",
        "steps": [
            "Отварить рис до полуготовности, смешать с фаршем и мелким луком.",
            "Разделить капусту на листья, бланшировать 2 минуты и завернуть начинку.",
            "Обжарить голубцы на масле, добавить томатную пасту, сметану и стакан воды.",
            "Тушить под крышкой ~35 минут на слабом огне.",
        ],
        "ingredients": [
            {"id": "cabbage", "amount": 800}, {"id": "minced_beef", "amount": 300},
            {"id": "rice", "amount": 120}, {"id": "onion", "amount": 100},
            {"id": "tomato_paste", "amount": 50}, {"id": "sour_cream", "amount": 100},
            {"id": "veg_oil", "amount": 30},
        ],
    },

    # Простой десерт
    {
        "id": "napoleon_cookies", "title": "«Наполеон» из печенья со сгущёнкой", "emoji": "🍰", "category": "десерт",
        "course": "dessert", "minutes": 15, "base_servings": 4, "rating": 4.8, "difficulty": "Легко",
        "tags": ["новогоднее", "быстро", "детское"],
        "description": "Любимый торт без духовки и возни с тестом — из печенья и сгущёнки",
        "steps": [
            "Смешать сгущённое молоко со сметаной до однородного крема.",
            "Выкладывать слоями: печенье, крем, печенье, крем.",
            "Охладить 1–2 часа, чтобы печенье размягчилось, и нарезать кусочками.",
        ],
        "ingredients": [
            {"id": "cookies", "amount": 300}, {"id": "condensed_milk", "amount": 380},
            {"id": "sour_cream", "amount": 200},
        ],
    },
]
