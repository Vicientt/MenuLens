# Feature 6 — Recommendation Engine

## Purpose

This is the **core product**. App không chỉ estimate calories, mà recommend món nào nên
gọi.

## User workflow

1. User selects restaurant/menu.
2. User enters goal:
   - cutting
   - maintain
   - bulking
   - high protein
   - under calories
   - budget
   - filling
3. App ranks dishes.
4. App returns:
   - top dishes by meal course
   - suggested combo
   - best / okay / avoid fallback lists
   - explanation

## Backend workflow

1. Load `menu_items`.
2. For each item:
   - classify `dish_group`
   - read `meal_course` from `dish_templates`
   - get calorie range
   - get risk scores
   - compute recommendation score
3. Sort by score.
4. Group recommendations by course, max 3 items per course.
5. Build a suggested combo in course priority order.
6. Generate explanation with LLM (Feature 7).
7. Save result to `recommendation_cache`.

## Meal course grouping

Each `dish_template` belongs to one high-level course:

```text
main
drink
dessert
appetizer
other
```

The combo builder uses this priority:

```text
main → drink → dessert → appetizer → other
```

Why:

- A user usually needs the main dish first.
- Drinks/desserts/appetizers are optional add-ons.
- If calories or budget are already used up, the engine should stop adding extras.

## Combo logic

For each course, the engine looks at the best-scoring non-avoid items and chooses the
first item that fits the remaining constraints.

```text
remaining_calories = calories_left - combo_calorie_max_so_far
remaining_budget = budget - combo_price_so_far
```

If no item in the current course fits, the combo stops.

Example:

```text
Budget: $20
Calories left: 900

main: Basil Chicken Rice, $14, 650-900 cal → selected
drink: Milk Tea, $6, 300-500 cal → would exceed calories → stop

Final combo:
Basil Chicken Rice
Total: 650-900 cal, $14
```

Per-course recommendation lists show at most 3 items:

```text
main: max 3
drink: max 3
dessert: max 3
appetizer: max 3
other: max 3
```

## Scoring logic

**Cutting**

```text
score = protein_score + fullness_score - calorie_risk - oil_risk - carb_risk
```

**High protein**

```text
score = protein_score * 2 + fullness_score - calorie_risk
```

**Budget**

```text
score = price_score + fullness_score + calorie_fit_score
```

**Bulking**

```text
score = protein_score + calorie_density + fullness_score
```

## Tech stack

- **Backend:** Python / FastAPI
- **Recommendation logic:** deterministic Python functions
- **LLM:** OpenAI via LangChain — **only for explanation**
- **Database:** Supabase Postgres
- **Cache:** `recommendation_cache` table first, Redis later

## Important architectural rule

> The LLM should **not** be the brain of recommendation.

```text
Backend scoring decides ranking.
LLM explains ranking.
```

## Core functions to build

```text
classify_dish()
estimate_calorie_range()
score_item()
rank_items()
group_by_course()
build_combo()
```

No LangGraph needed (see [`../06-ai-and-langchain.md`](../06-ai-and-langchain.md)).
