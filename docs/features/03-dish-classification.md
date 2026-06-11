# Feature 3 — Dish Classification

## Purpose

App **không** estimate calories bằng cách để LLM đoán trực tiếp. App classify món thành
một **nhóm món (dish group)** trước.

Examples:

```text
Pad Thai            → fried_noodle
Tom Yum             → soup
Pho                 → noodle_soup
Basil Chicken Rice  → rice_plate
Green Curry         → curry_with_rice
```

## Why classify first?

Calorie estimate doesn't start from the dish name, it starts from
**structure / cooking method**:

- fried noodle → high oil + high carb
- soup → lower oil
- noodle soup → filling but carb medium-high
- curry + rice → coconut milk/cream + rice
- fried rice → large portion + high oil

## Workflow

1. Input: menu item name.
2. Check if the item already exists in `dish_name_mappings`.
3. If yes → return `dish_group`.
4. If no → use LangChain + LLM to infer `dish_group`.
5. Save the inferred result as a provisional mapping.

> LLM is only called for **unknown** dishes, then the mapping is cached forever.

## Tech stack

- LangChain
- Gemini Flash-Lite
- Supabase Postgres
- Optional later: pgvector embedding search for similar dishes

## Required data

Table `dish_templates` (see [Feature 4](./04-dish-templates.md)):

```text
id
dish_group
examples
calorie_min
calorie_max
protein_score
fullness_score
oil_risk
carb_risk
confidence_default
reason
```

Table `dish_name_mappings`:

```text
id
dish_name
normalized_dish_name
dish_group
confidence
source
created_at
```
