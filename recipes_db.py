"""
База рецептов. Каждый рецепт — объект Recipe с обязательными
и необязательными ингредиентами.
"""

from dataclasses import dataclass, field


@dataclass
class Recipe:
    id: str
    name: str
    category: str               # "завтрак", "суп", "основное", "салат", "выпечка"
    required: list[str]         # обязательные ингредиенты
    optional: list[str] = field(default_factory=list)  # необязательные
    time_minutes: int = 30
    difficulty: str = "средняя"  # "лёгкая", "средняя", "сложная"
    description: str = ""


# ─────────────────────────────────────────────
RECIPES: list[Recipe] = [

    # ════ ЗАВТРАКИ ════
    Recipe(
        id="omelette",
        name="Классический омлет",
        category="завтрак",
        required=["яйца", "сливочное масло", "соль"],
        optional=["молоко", "сыр", "зелень укропа"],
        time_minutes=10, difficulty="лёгкая",
        description="Нежный омлет на сливочном масле — быстрый и сытный завтрак.",
    ),
    Recipe(
        id="porridge",
        name="Овсяная каша",
        category="завтрак",
        required=["овсянка", "молоко", "соль"],
        optional=["сахар", "сливочное масло"],
        time_minutes=15, difficulty="лёгкая",
        description="Классическая овсянка на молоке.",
    ),
    Recipe(
        id="pancakes",
        name="Блины",
        category="завтрак",
        required=["мука", "яйца", "молоко", "сахар", "соль", "растительное масло"],
        optional=["сливочное масло", "сметана"],
        time_minutes=30, difficulty="средняя",
        description="Тонкие русские блины.",
    ),
    Recipe(
        id="scrambled_eggs",
        name="Яичница-болтунья",
        category="завтрак",
        required=["яйца", "соль", "растительное масло"],
        optional=["помидоры", "сыр"],
        time_minutes=7, difficulty="лёгкая",
        description="Простая яичница за 7 минут.",
    ),

    # ════ СУПЫ ════
    Recipe(
        id="borscht",
        name="Борщ",
        category="суп",
        required=["свекла", "капуста", "картофель", "морковь", "лук",
                  "томатная паста", "растительное масло", "соль"],
        optional=["говядина", "сметана", "петрушка", "чеснок"],
        time_minutes=90, difficulty="средняя",
        description="Наваристый украинский борщ.",
    ),
    Recipe(
        id="chicken_soup",
        name="Куриный суп с лапшой",
        category="суп",
        required=["куриная грудка", "картофель", "морковь", "лук",
                  "макароны", "соль"],
        optional=["петрушка", "черный перец", "лавровый лист"],
        time_minutes=50, difficulty="лёгкая",
        description="Лёгкий куриный суп с домашней лапшой.",
    ),
    Recipe(
        id="tomato_soup",
        name="Томатный суп",
        category="суп",
        required=["помидоры", "лук", "чеснок", "растительное масло", "соль"],
        optional=["сливки", "базилик", "сахар"],
        time_minutes=35, difficulty="лёгкая",
        description="Кремовый томатный суп с базиликом.",
    ),
    Recipe(
        id="lentil_soup",
        name="Суп из чечевицы",
        category="суп",
        required=["чечевица", "морковь", "лук", "чеснок",
                  "растительное масло", "соль"],
        optional=["томатная паста", "черный перец", "кинза"],
        time_minutes=40, difficulty="лёгкая",
        description="Сытный постный суп.",
    ),

    # ════ ОСНОВНЫЕ БЛЮДА ════
    Recipe(
        id="fried_rice",
        name="Жареный рис с яйцом",
        category="основное",
        required=["рис", "яйца", "растительное масло", "соль"],
        optional=["соевый соус", "лук", "морковь", "горох"],
        time_minutes=20, difficulty="лёгкая",
        description="Азиатский жареный рис — быстро и вкусно.",
    ),
    Recipe(
        id="pasta_carbonara",
        name="Паста Карбонара",
        category="основное",
        required=["макароны", "яйца", "сыр", "соль", "черный перец"],
        optional=["сливочное масло"],
        time_minutes=25, difficulty="средняя",
        description="Классическая итальянская паста без сливок.",
    ),
    Recipe(
        id="buckwheat_with_meat",
        name="Гречка с мясом",
        category="основное",
        required=["гречка", "лук", "морковь", "растительное масло", "соль"],
        optional=["говядина", "свинина", "черный перец", "томатная паста"],
        time_minutes=45, difficulty="средняя",
        description="Гречка по-купечески — сытное домашнее блюдо.",
    ),
    Recipe(
        id="stuffed_peppers",
        name="Фаршированные перцы",
        category="основное",
        required=["перец", "фарш", "рис", "лук", "морковь",
                  "томатная паста", "соль"],
        optional=["сметана", "чеснок", "черный перец"],
        time_minutes=70, difficulty="средняя",
        description="Классическое блюдо из фаршированных болгарских перцев.",
    ),
    Recipe(
        id="chicken_stir_fry",
        name="Курица с овощами на сковороде",
        category="основное",
        required=["куриная грудка", "лук", "морковь", "растительное масло", "соль"],
        optional=["перец", "кабачок", "чеснок", "соевый соус"],
        time_minutes=30, difficulty="лёгкая",
        description="Быстрое блюдо из куриного филе с сезонными овощами.",
    ),
    Recipe(
        id="mashed_potato",
        name="Картофельное пюре",
        category="основное",
        required=["картофель", "молоко", "сливочное масло", "соль"],
        optional=["яйца", "сыр"],
        time_minutes=25, difficulty="лёгкая",
        description="Нежное пюре — универсальный гарнир.",
    ),
    Recipe(
        id="braised_eggplant",
        name="Тушёные баклажаны с помидорами",
        category="основное",
        required=["баклажан", "помидоры", "лук", "чеснок",
                  "растительное масло", "соль"],
        optional=["перец", "базилик", "сахар"],
        time_minutes=35, difficulty="лёгкая",
        description="Лёгкое вегетарианское блюдо.",
    ),

    # ════ САЛАТЫ ════
    Recipe(
        id="olivier",
        name="Оливье",
        category="салат",
        required=["картофель", "яйца", "огурцы", "горох", "майонез", "соль"],
        optional=["морковь", "куриная грудка"],
        time_minutes=40, difficulty="лёгкая",
        description="Любимый праздничный салат.",
    ),
    Recipe(
        id="greek_salad",
        name="Греческий салат",
        category="салат",
        required=["помидоры", "огурцы", "перец", "лук", "соль",
                  "растительное масло"],
        optional=["сыр", "базилик", "черный перец"],
        time_minutes=10, difficulty="лёгкая",
        description="Освежающий греческий салат.",
    ),
    Recipe(
        id="carrot_salad",
        name="Морковный салат",
        category="салат",
        required=["морковь", "чеснок", "растительное масло", "соль"],
        optional=["сахар", "лимон", "петрушка"],
        time_minutes=10, difficulty="лёгкая",
        description="Простой и полезный витаминный салат.",
    ),

    # ════ ВЫПЕЧКА ════
    Recipe(
        id="simple_cookies",
        name="Печенье «5 минут»",
        category="выпечка",
        required=["мука", "сливочное масло", "сахар", "яйца"],
        optional=["соль", "ванильный сахар"],
        time_minutes=25, difficulty="лёгкая",
        description="Быстрое рассыпчатое печенье без раскатки.",
    ),
    Recipe(
        id="banana_bread",
        name="Банановый хлеб",
        category="выпечка",
        required=["банан", "мука", "яйца", "сахар", "сливочное масло"],
        optional=["сода", "соль", "орехи"],
        time_minutes=60, difficulty="средняя",
        description="Влажный банановый кекс из перезрелых бананов.",
    ),
    Recipe(
        id="syrniki",
        name="Сырники",
        category="выпечка",
        required=["творог", "яйца", "мука", "сахар", "соль"],
        optional=["ванильный сахар", "сметана", "растительное масло"],
        time_minutes=25, difficulty="лёгкая",
        description="Нежные творожники — отличный завтрак.",
    ),
]
