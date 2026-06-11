# 08 — Build Roadmap

Build foundations before fancy features.

## Foundations (build these first)

### Foundation 1 — Database schema

Build all tables (see [`04-database-schema.md`](./04-database-schema.md)). MVP-critical:
`restaurants`, `menus`, `menu_items`, `dish_templates`, `dish_name_mappings`,
`recommendation_cache`.

### Foundation 2 — Dish template seed data

Create initial template CSV/JSON. Start with 10–15 dish groups:

```text
soup
noodle_soup
fried_noodle
fried_rice
rice_plate
curry_with_rice
bowl
salad_or_light_side
fried_appetizer
sandwich_or_wrap
grilled_plate
deep_fried_main
dessert
drink
side_starch
```

Each template includes: `dish_group, examples, calorie_min, calorie_max, protein_score,
fullness_score, oil_risk, carb_risk, confidence_default, reason`. This is the core
knowledge base.

### Foundation 3 — Restaurant lookup flow

```text
Enter restaurant name + city + state → check DB → existing or create new
```

Do this **before** menu upload.

### Foundation 4 — Menu parsing pipeline

```text
Upload menu image → OCR → LLM cleanup → structured menu_items → save to DB
```

### Foundation 5 — Recommendation engine

Build deterministic Python functions:

```text
classify_dish()
estimate_calorie_range()
score_item()
rank_items()
```

No LangGraph needed.

### Foundation 6 — Explanation layer

Build a LangChain prompt:

```text
Input:  goal, top choices, avoid list, reason codes
Output: short explanation, order advice
```

---

## Build phases

### Phase 0 — Planning

Define target user, restaurant identity rule, dish template groups, MVP scope.
**Output:** database schema, template CSV, UI wireframe.

### Phase 1 — Backend foundation

Build FastAPI endpoints:

```text
GET  /health
POST /restaurants/search
POST /restaurants/create
POST /menus/upload
POST /menus/parse
POST /recommend/menu
```

Set up: Supabase, storage bucket, environment variables, optional local dev Docker.

### Phase 2 — Frontend foundation

Build pages:

```text
/
login
/restaurants
/restaurants/new
/menus/upload
/recommend
/results
```

UI flow: restaurant info → DB check → menu upload if needed → goal input → results.

### Phase 3 — Menu OCR + LangChain parser

Implement Tesseract OCR, LangChain structured output parser, Gemini model call, JSON
validation, error fallback. On parser failure → show raw OCR text and let the user edit.

### Phase 4 — Dish classification + recommendation

Implement `dish_name_mappings`, `dish_templates`, LLM classification fallback, score
function, ranking output.

### Phase 5 — Saved restaurants

Save restaurant, view saved restaurants, select a saved restaurant, recommend using the
existing menu.

### Phase 6 — Compare restaurants

Select 2–5 saved restaurants, run recommendation per restaurant, compare best orders,
rank restaurants.

### Phase 7 — Feedback & restaurant memory

Post-meal feedback → `community_reports` → daily aggregation → `restaurant_memory`
modifier.

### Phase 8 — Optimization

Add `image_hash` cache, `text_hash` cache, `recommendation_cache`, dish mapping cache,
rate limits. See [`07-caching-and-optimization.md`](./07-caching-and-optimization.md).
