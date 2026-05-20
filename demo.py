"""
demo.py — Демонстрация алгоритма без интерактивного ввода.

Запуск:  python demo.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from matcher import find_cookable_recipes, get_shopping_list, ingredient_coverage_stats
from ingredients import parse_pantry


# ─────────────────────────────────────────────────────────────────
# Тестовая кладовка (используем синонимы и неточные названия)
# ─────────────────────────────────────────────────────────────────
MY_PANTRY = [
    "яйца", "молоко", "масло сливочное",     # молочные
    "мука", "сахар", "соль",                  # базовые
    "подсолнечное масло",                     # синоним растительного масла
    "макароны",                               # крупы
    "лук репчатый", "морковка", "картошка",  # овощи (синонимы)
    "чеснок", "томатная паста",
    "куриное филе",                           # синоним куриной грудки
    "сыр", "черный перец",
    "помидоры", "огурцы",
    "горошек",                                # синоним гороха
    "майонез",
    "творог", "гречка",
    "рис",
]


def separator(title: str = "", char: str = "─", width: int = 60):
    if title:
        pad = (width - len(title) - 2) // 2
        print(f"\n{'─' * pad} {title} {'─' * pad}")
    else:
        print("─" * width)


def main():
    print("=" * 60)
    print(" RECIPE MATCHER — Демонстрация алгоритма")
    print("=" * 60)

    # 1. Нормализация кладовки
    separator("1. Нормализация ингредиентов")
    pantry_normalized = parse_pantry(MY_PANTRY)
    print(f"  Исходных записей : {len(MY_PANTRY)}")
    print(f"  После нормализации: {len(pantry_normalized)}")
    print(f"  Пример: «подсолнечное масло» → «растительное масло»")
    print(f"  Пример: «картошка» → «картофель»")
    print(f"  Пример: «куриное филе» → «куриная грудка»")

    # 2. Полный поиск (только то, что можно приготовить)
    separator("2. Рецепты без похода в магазин")
    results = find_cookable_recipes(MY_PANTRY)
    cookable = [r for r in results if r.can_cook_now]
    print(f"  Доступно прямо сейчас: {len(cookable)} рецептов\n")
    for i, res in enumerate(cookable, 1):
        opt_note = ""
        if res.missing_optional:
            opt_note = f"  (+ можно добавить: {', '.join(res.missing_optional[:2])})"
        icon = "✅" if res.match_type == "full" else "☑️ "
        print(f"  {icon} {i:2d}. {res.recipe.name:30s}  "
              f"score={res.score:.0%}  {res.recipe.time_minutes} мин"
              f"{opt_note}")

    # 3. Фильтр по категории
    separator("3. Только завтраки")
    breakfasts = find_cookable_recipes(MY_PANTRY, category="завтрак")
    for res in breakfasts:
        if res.can_cook_now:
            print(f"  • {res.recipe.name} ({res.recipe.difficulty})")

    # 4. Частичные совпадения (не хватает 1-2 обязательных)
    separator("4. Частичные совпадения (score ≥ 60%)")
    partial = find_cookable_recipes(
        MY_PANTRY,
        include_partial=True,
        max_missing_required=99,
    )
    near_miss = [r for r in partial
                 if not r.can_cook_now
                 and r.score >= 0.6
                 and len(r.missing_required) <= 2]
    for res in near_miss:
        missing = ", ".join(res.missing_required)
        print(f"  ⚠️  {res.recipe.name:30s}  не хватает: {missing}")

    # 5. Список покупок
    separator("5. Список покупок для 'Борщ'")
    shopping = get_shopping_list(MY_PANTRY, ["borscht"])
    for item in shopping.get("borscht", []):
        print(f"  □ {item}")

    # 6. Статистика кладовки
    separator("6. Статистика покрытия рецептов")
    stats = ingredient_coverage_stats(MY_PANTRY)
    print(f"  Продуктов в кладовке : {stats['pantry_size']}")
    print(f"  Всего рецептов в базе: {stats['total_recipes']}")
    print(f"  Можно приготовить    : {stats['cookable_now']} "
          f"({stats['coverage_pct']}%)\n")
    for cat, s in stats["by_category"].items():
        bar = "█" * s["cookable"] + "░" * (s["total"] - s["cookable"])
        print(f"  {cat:12s} [{bar}] {s['cookable']}/{s['total']}")

    print("\n" + "=" * 60)
    print(" Демонстрация завершена. Запустите cli.py для интерактива.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
