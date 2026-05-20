"""
CLI-интерфейс для Recipe Matcher.
Запуск:  python cli.py
"""

import sys
import os
import textwrap

# Добавляем путь к модулям
sys.path.insert(0, os.path.dirname(__file__))

from matcher import find_cookable_recipes, get_shopping_list, ingredient_coverage_stats
from recipes_db import RECIPES

# ─── Цвета ANSI ──────────────────────────────────────────────────────────────

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    CYAN    = "\033[96m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    WHITE   = "\033[97m"
    BG_DARK = "\033[40m"

def color(text: str, *codes: str) -> str:
    return "".join(codes) + text + C.RESET

def header(text: str) -> str:
    width = 60
    line = "═" * width
    return (
        f"\n{color(line, C.CYAN)}\n"
        f"{color(f'  {text}', C.BOLD, C.WHITE)}\n"
        f"{color(line, C.CYAN)}"
    )

def subheader(text: str) -> str:
    return color(f"\n── {text} ", C.BOLD, C.CYAN) + color("─" * (50 - len(text)), C.DIM)

def badge(text: str, kind: str = "info") -> str:
    colors = {
        "ok":      (C.GREEN,   "✅"),
        "warn":    (C.YELLOW,  "⚠️ "),
        "error":   (C.RED,     "❌"),
        "info":    (C.CYAN,    "ℹ️ "),
        "star":    (C.MAGENTA, "⭐"),
    }
    clr, icon = colors.get(kind, (C.WHITE, "•"))
    return f"{icon} {color(text, clr)}"

# ─── Ввод кладовки ────────────────────────────────────────────────────────────

def prompt_pantry() -> list[str]:
    print(header("🥘  RECIPE MATCHER — Поиск рецептов по кладовке"))
    print(color("\nВведите продукты, которые у вас есть.", C.WHITE))
    print(color("Можно через запятую или по одному (пустая строка — завершить):\n", C.DIM))

    raw = input(color("  Ваши продукты > ", C.BOLD, C.CYAN)).strip()
    if not raw:
        return []

    if "," in raw:
        items = [x.strip() for x in raw.split(",") if x.strip()]
    else:
        items = [raw]
        print(color("  (добавьте ещё или нажмите Enter)", C.DIM))
        while True:
            line = input(color("  + ещё продукт > ", C.CYAN)).strip()
            if not line:
                break
            items.extend(x.strip() for x in line.split(",") if x.strip())

    return items


# ─── Отображение рецепта ──────────────────────────────────────────────────────

def render_recipe(res, idx: int, verbose: bool = False):
    recipe = res.recipe

    diff_colors = {"лёгкая": C.GREEN, "средняя": C.YELLOW, "сложная": C.RED}
    diff_clr = diff_colors.get(recipe.difficulty, C.WHITE)

    # Заголовок рецепта
    print(f"\n  {color(str(idx), C.DIM)}. {color(recipe.name, C.BOLD, C.WHITE)}")
    print(f"     {color(recipe.category.upper(), C.MAGENTA)} │ "
          f"{color(recipe.difficulty, diff_clr)} │ "
          f"{color(f'{recipe.time_minutes} мин', C.CYAN)} │ "
          f"Score: {color(f'{res.score:.0%}', C.YELLOW)}")

    if verbose:
        desc = textwrap.fill(recipe.description, width=52, initial_indent="     ", subsequent_indent="     ")
        print(color(desc, C.DIM))

    # Статус
    print(f"     {res.summary_line()}")

    if verbose and res.present_required:
        ing_list = ", ".join(res.present_required)
        print(f"     {color('✓ есть: ', C.GREEN)}{color(ing_list, C.DIM)}")

    if verbose and res.missing_optional:
        ing_list = ", ".join(res.missing_optional)
        print(f"     {color('+ по желанию: ', C.CYAN)}{color(ing_list, C.DIM)}")


# ─── Статистика ───────────────────────────────────────────────────────────────

def render_stats(stats: dict):
    print(subheader("Статистика"))

    bar_len = 30
    pct = stats["coverage_pct"] / 100
    filled = int(bar_len * pct)
    bar = color("█" * filled, C.GREEN) + color("░" * (bar_len - filled), C.DIM)

    print(f"\n  Кладовка: {color(str(stats['pantry_size']), C.CYAN)} продуктов")
    print(f"  База:     {color(str(stats['total_recipes']), C.WHITE)} рецептов")
    print(f"  Доступно: {color(str(stats['cookable_now']), C.GREEN)} рецептов  [{bar}]  "
          f"{color(f\"{stats['coverage_pct']}%\", C.YELLOW)}")

    print()
    for cat, s in stats["by_category"].items():
        cook_str = color(f"{s['cookable']}/{s['total']}", C.GREEN if s['cookable'] > 0 else C.DIM)
        print(f"    {color(cat.capitalize():12s}, C.WHITE)}  {cook_str}")


# ─── Главное меню ─────────────────────────────────────────────────────────────

def main_menu(pantry: list[str]):
    while True:
        print(subheader("Меню"))
        print(color("\n  1", C.BOLD) + " — Все блюда (можно приготовить сейчас)")
        print(color("  2", C.BOLD) + " — Подробный список (с описаниями)")
        print(color("  3", C.BOLD) + " — Фильтр по категории")
        print(color("  4", C.BOLD) + " — Включить частичные совпадения")
        print(color("  5", C.BOLD) + " — Список покупок для блюда")
        print(color("  6", C.BOLD) + " — Статистика кладовки")
        print(color("  7", C.BOLD) + " — Изменить кладовку")
        print(color("  0", C.BOLD) + " — Выход\n")

        choice = input(color("  Выбор > ", C.BOLD, C.CYAN)).strip()

        if choice == "1":
            results = find_cookable_recipes(pantry)
            _show_results(results, pantry)

        elif choice == "2":
            results = find_cookable_recipes(pantry)
            _show_results(results, pantry, verbose=True)

        elif choice == "3":
            cats = sorted({r.category for r in RECIPES})
            print(color("\n  Категории: ", C.CYAN) + ", ".join(cats))
            cat = input(color("  Категория > ", C.CYAN)).strip().lower()
            results = find_cookable_recipes(pantry, category=cat)
            _show_results(results, pantry, verbose=True)

        elif choice == "4":
            results = find_cookable_recipes(
                pantry,
                include_partial=True,
                max_missing_required=99,
            )
            # Показываем частичные отдельно
            cookable = [r for r in results if r.can_cook_now]
            partial  = [r for r in results if not r.can_cook_now and r.score >= 0.5]
            _show_results(cookable, pantry)
            if partial:
                print(color("\n  — Почти готово (не хватает 1-2 ингредиента) —", C.YELLOW))
                for i, res in enumerate(partial[:10], 1):
                    render_recipe(res, i, verbose=True)

        elif choice == "5":
            results = find_cookable_recipes(pantry)
            if not results:
                print(badge("Нет доступных рецептов", "error"))
                continue
            print(color("\n  Введите номер рецепта из списка:", C.WHITE))
            for i, r in enumerate(results, 1):
                print(f"  {i}. {r.recipe.name}")
            try:
                n = int(input(color("  Номер > ", C.CYAN)).strip()) - 1
                chosen_id = results[n].recipe.id
                shopping = get_shopping_list(pantry, [chosen_id])
                missing = shopping.get(chosen_id, [])
                if missing:
                    print(color("\n  Список покупок:\n", C.BOLD))
                    for item in missing:
                        print(f"   □  {color(item, C.WHITE)}")
                else:
                    print(badge("Ничего покупать не нужно!", "ok"))
            except (ValueError, IndexError):
                print(badge("Неверный номер", "error"))

        elif choice == "6":
            stats = ingredient_coverage_stats(pantry)
            render_stats(stats)

        elif choice == "7":
            return None   # перезапуск ввода кладовки

        elif choice == "0":
            print(color("\n  До свидания! 👋\n", C.CYAN))
            sys.exit(0)


def _show_results(results: list, pantry: list[str], verbose: bool = False):
    cookable = [r for r in results if r.can_cook_now]
    print(subheader(f"Результаты — {len(cookable)} блюд доступно"))

    if not cookable:
        print(badge("Ни одного блюда не найдено для вашей кладовки :(", "error"))
        print(color("  Попробуйте добавить продуктов или выбрать пункт 4.\n", C.DIM))
        return

    for i, res in enumerate(cookable, 1):
        render_recipe(res, i, verbose=verbose)
    print()


# ─── Точка входа ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    while True:
        pantry = prompt_pantry()
        if not pantry:
            print(badge("Список продуктов пуст. Попробуйте снова.", "warn"))
            continue
        print(color(f"\n  Распознано продуктов: {len(pantry)}", C.GREEN))
        main_menu(pantry)
