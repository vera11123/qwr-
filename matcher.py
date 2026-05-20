"""
Алгоритм систематизации данных:
сопоставление кладовки пользователя с базой рецептов.
"""

from dataclasses import dataclass, field
from typing import Optional
from ingredients import normalize, parse_pantry
from recipes_db import Recipe, RECIPES


# ─── Типы результатов ─────────────────────────────────────────────────────────

@dataclass
class RecipeResult:
    recipe: Recipe
    match_type: str          # "full" | "missing_optional" | "partial"
    missing_required: list[str] = field(default_factory=list)
    missing_optional: list[str] = field(default_factory=list)
    present_required: list[str] = field(default_factory=list)
    present_optional: list[str] = field(default_factory=list)
    score: float = 0.0       # 0.0 – 1.0; чем выше, тем лучше

    @property
    def can_cook_now(self) -> bool:
        """True, если все обязательные ингредиенты есть."""
        return len(self.missing_required) == 0

    @property
    def missing_count(self) -> int:
        return len(self.missing_required) + len(self.missing_optional)

    def summary_line(self) -> str:
        if self.match_type == "full":
            return "✅ Все ингредиенты есть"
        if self.match_type == "missing_optional":
            missing = ", ".join(self.missing_optional)
            return f"✅ Можно приготовить (не хватает необязательных: {missing})"
        req = ", ".join(self.missing_required)
        return f"❌ Не хватает: {req}"


# ─── Основной алгоритм ────────────────────────────────────────────────────────

def _check_recipe(recipe: Recipe, pantry: set[str]) -> RecipeResult:
    """Анализирует один рецепт относительно кладовки."""
    present_req, missing_req = [], []
    present_opt, missing_opt = [], []

    for ing in recipe.required:
        canon = normalize(ing)
        if canon in pantry:
            present_req.append(canon)
        else:
            missing_req.append(canon)

    for ing in recipe.optional:
        canon = normalize(ing)
        if canon in pantry:
            present_opt.append(canon)
        else:
            missing_opt.append(canon)

    # Тип совпадения
    if not missing_req and not missing_opt:
        match_type = "full"
    elif not missing_req:
        match_type = "missing_optional"
    else:
        match_type = "partial"

    # Скоринг: важность обязательных > опциональных
    total_req = len(recipe.required)
    total_opt = max(len(recipe.optional), 1)
    req_ratio = len(present_req) / total_req if total_req else 1.0
    opt_ratio = len(present_opt) / total_opt if total_opt else 0.0
    score = req_ratio * 0.8 + opt_ratio * 0.2

    return RecipeResult(
        recipe=recipe,
        match_type=match_type,
        missing_required=missing_req,
        missing_optional=missing_opt,
        present_required=present_req,
        present_optional=present_opt,
        score=round(score, 3),
    )


def find_cookable_recipes(
    pantry_raw: list[str],
    recipes: list[Recipe] = RECIPES,
    *,
    include_partial: bool = False,
    min_score: float = 0.0,
    category: Optional[str] = None,
    max_missing_required: int = 0,
) -> list[RecipeResult]:
    """
    Главная функция: возвращает рецепты, которые можно приготовить.

    Параметры
    ---------
    pantry_raw          : список продуктов пользователя (любой регистр/синонимы)
    recipes             : база рецептов (по умолчанию встроенная)
    include_partial     : включать блюда с нехватающими обязательными ингредиентами
    min_score           : порог релевантности (0.0–1.0)
    category            : фильтр по категории («завтрак», «суп» и т.д.)
    max_missing_required: сколько обязательных ингредиентов разрешено отсутствовать
                          (0 = строгий режим, только то, что можно приготовить сейчас)
    """
    pantry = parse_pantry(pantry_raw)

    results: list[RecipeResult] = []
    for recipe in recipes:
        if category and recipe.category.lower() != category.lower():
            continue

        res = _check_recipe(recipe, pantry)

        if res.score < min_score:
            continue

        if not include_partial and not res.can_cook_now:
            if len(res.missing_required) > max_missing_required:
                continue

        results.append(res)

    # Сортировка: сначала «full», затем «missing_optional», затем «partial»;
    # внутри группы — по убыванию score.
    order = {"full": 0, "missing_optional": 1, "partial": 2}
    results.sort(key=lambda r: (order[r.match_type], -r.score))

    return results


# ─── Дополнительные утилиты ───────────────────────────────────────────────────

def get_shopping_list(
    pantry_raw: list[str],
    recipe_ids: list[str],
    recipes: list[Recipe] = RECIPES,
) -> dict[str, list[str]]:
    """
    Составляет список покупок для набора рецептов.

    Возвращает словарь {recipe_id: [недостающие ингредиенты]}.
    """
    pantry = parse_pantry(pantry_raw)
    recipe_map = {r.id: r for r in recipes}
    result = {}
    for rid in recipe_ids:
        if rid not in recipe_map:
            continue
        checked = _check_recipe(recipe_map[rid], pantry)
        result[rid] = checked.missing_required + checked.missing_optional
    return result


def ingredient_coverage_stats(pantry_raw: list[str]) -> dict:
    """
    Статистика: сколько рецептов доступно при текущей кладовке.
    """
    pantry = parse_pantry(pantry_raw)
    all_results = [_check_recipe(r, pantry) for r in RECIPES]

    by_category: dict[str, dict] = {}
    for res in all_results:
        cat = res.recipe.category
        if cat not in by_category:
            by_category[cat] = {"total": 0, "cookable": 0, "partial": 0}
        by_category[cat]["total"] += 1
        if res.can_cook_now:
            by_category[cat]["cookable"] += 1
        elif res.score >= 0.6:
            by_category[cat]["partial"] += 1

    cookable_total = sum(1 for r in all_results if r.can_cook_now)
    return {
        "pantry_size": len(pantry),
        "total_recipes": len(RECIPES),
        "cookable_now": cookable_total,
        "coverage_pct": round(cookable_total / len(RECIPES) * 100, 1),
        "by_category": by_category,
    }
