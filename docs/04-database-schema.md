# 04 — Database Schema

All tables live in **Supabase Postgres**.

## Table inventory

```text
users
restaurants
saved_restaurants
menus
menu_items
dish_templates
dish_courses
dish_name_mappings
recommendation_cache
menu_scan_cache
community_reports
restaurant_memory
```

For the MVP, the most important tables are:

```text
restaurants
menus
menu_items
dish_templates
dish_name_mappings
recommendation_cache
```

---

## `restaurants`

```text
id
name
normalized_name
city
state
county
created_by_user_id
created_at
updated_at
```

Matching for MVP: simple **normalized exact match** on `normalized_name + city + state`.
No GPS / Google Places / fuzzy search yet.

## `menus`

```text
id
restaurant_id
menu_version
source_type
raw_text
normalized_text_hash
image_hash
is_active
created_at
updated_at
```

## `menu_items`

```text
id
menu_id
name
description
price
category
cuisine_type
created_at
```

## `dish_templates`

The core "knowledge base" for recommendation.

```text
id
dish_group
meal_course
calorie_min
calorie_max
protein_score
fullness_score
oil_risk
carb_risk
confidence_default
reason
```

`meal_course` controls combo building and high-level menu grouping. It should be one of:

```text
main
drink
dessert
appetizer
other
```

## `dish_courses`

Lookup table for high-level menu courses.

```text
code
label
combo_priority
created_at
```

Why this exists:

- keeps course names consistent,
- lets the backend build combos in a stable order,
- avoids treating drinks/desserts/appetizers like main dishes.

## `dish_name_mappings`

Maps a specific dish name to a `dish_group` so we don't re-classify with an LLM.

```text
id
dish_name
normalized_dish_name
dish_group
confidence
source
created_at
```

## `recommendation_cache`

Caches recommendation results keyed by restaurant + menu version + goal bucket.
See cache key design in [`07-caching-and-optimization.md`](./07-caching-and-optimization.md).

## `menu_scan_cache`

```text
image_hash
normalized_text_hash
menu_id
ocr_result
created_at
```

Avoids re-running OpenAI menu image parsing when the same image or same menu text appears again.

## `saved_restaurants`

```text
user_id
restaurant_id
created_at
label
```

## `community_reports`

Post-meal feedback used to build the restaurant memory data moat.

```text
id
user_id
restaurant_id
menu_item_id
portion_size
oiliness
estimate_accuracy
created_at
```

## `restaurant_memory`

Aggregated learned behavior per restaurant + dish.

```text
restaurant_id
menu_item_id
portion_modifier
oil_modifier
confidence_score
num_reports
last_updated
```

---

## Relationships (logical)

```text
users        1───*  saved_restaurants  *───1  restaurants
restaurants  1───*  menus              1───*  menu_items
menu_items   *───1  dish_name_mappings *───1  dish_templates (via dish_group)
restaurants  1───*  community_reports  ──►  restaurant_memory (aggregated)
```
