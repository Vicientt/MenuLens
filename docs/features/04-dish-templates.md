# Feature 4 — Dish Templates

## Purpose

Dish templates là **nền móng quan trọng nhất** của app. MVP không tính từng gram — thay
vào đó app dùng **template range** cho từng nhóm món.

Example:

```text
fried_noodle:
  examples: Pad Thai, Pad See Ew, Lo Mein
  calorie range: 850–1300
  oil risk: high
  carb risk: high
  protein: medium
  fullness: high
```

## Dish groups (MVP)

| # | dish_group | Examples | Calorie range |
| --- | --- | --- | --- |
| 1 | soup / light soup | Tom Yum, Miso Soup | 150–350 |
| 2 | noodle_soup | Pho, Bun Bo Hue, Ramen, Udon | 600–1000 |
| 3 | fried_noodle | Pad Thai, Pad See Ew, Lo Mein, Chow Mein | 850–1300 |
| 4 | fried_rice | Thai/Chinese/Kimchi Fried Rice | 850–1400 |
| 5 | rice_plate | Com Tam, Basil Chicken Rice, Teriyaki Rice | 650–1100 |
| 6 | curry_with_rice | Thai Green/Red Curry, Indian/Japanese Curry | 800–1300 |
| 7 | bowl | Chipotle Bowl, Bibibop Bowl, Poke Bowl | 600–1100 |
| 8 | salad_or_light_side | Som Tam, Green Salad, Seaweed Salad | 100–400 |
| 9 | fried_appetizer | Spring Rolls, Crab Rangoon, Tempura, Fried Dumplings | 300–800 |
| 10 | sandwich_or_wrap | Banh Mi, Shawarma Wrap, Gyro, Sandwich | 500–1000 |

Foundation target also includes (see [build roadmap](../08-build-roadmap.md)):
`grilled_plate`, `deep_fried_main`, `dessert`, `drink`, `side_starch`.

## How to build templates (don't fully fabricate them)

1. **USDA FoodData Central** — nutrient data for base components: rice, noodles, chicken,
   beef, shrimp, tofu, egg, oil, coconut milk, peanuts, vegetables.
2. **Open Food Facts** — packaged products: sauces, drinks, snacks, packaged noodles,
   bottled sauce.
3. **MenuStat** — reference restaurant-style calorie ranges from chain restaurants.
4. **Cooking method / dish structure** — fried, soup, rice-based, noodle-based,
   curry/creamy, deep-fried, salad/light side.

## Tech stack

- Supabase Postgres table
- Optional: Python seed script
- Optional: CSV file to maintain templates more easily

## Required base before building Recommendation

- 20–40 dish templates
- dish group ranges
- oil / carb / protein / fullness scores
- sample dish examples per group

## Table

`dish_templates`:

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
