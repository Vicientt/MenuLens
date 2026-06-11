# Feature 5 — Calorie Range Estimator

## Purpose

App không nói "Pad Thai = 843 calories". App nói:

```text
Pad Thai estimate: 900–1300 calories
Confidence: medium
```

Vì local restaurant không thể biết chính xác calories do portion, oil, sauce,
rice/noodle size thay đổi.

## Workflow

1. Get menu item.
2. Get `dish_group` from classification (Feature 3).
3. Retrieve `dish_template` (Feature 4).
4. Apply restaurant memory modifier if available (Feature 10).
5. Return `calorie_min`, `calorie_max`, `confidence`.

## MVP logic

Very simple mapping:

```text
dish_group → template calorie range
```

Example:

```text
Pad Thai → fried_noodle → 850–1300 calories
```

Refine later with component-level calculation (USDA/Open Food Facts).

## Tech stack

- Python rule-based function inside FastAPI
- Supabase table `dish_templates`
- Optional later: USDA / Open Food Facts cache

## Required data

- `dish_templates`
- `dish_name_mappings`
- optional `restaurant_memory`
