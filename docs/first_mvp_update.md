# MenuLens — Build Report (through June 2025)

Status snapshot of what has been implemented in the MVP codebase, database schema, and project layout.

---

## 1. What MenuLens Is

**MenuLens** is an eating-out decision engine. Users pick a restaurant, upload or reuse a menu, set a goal (cutting, budget, high protein, etc.), and get **deterministic recommendations** — not LLM guesses for calories or ranking.

**Core architectural rule:**

```text
Backend decides ranking, calorie ranges, and combo logic.
LLM only: parse menu images, classify unknown dish names, write explanations.
```

**Stack:** FastAPI + LangChain (OpenAI) · Next.js · Supabase (Postgres + Storage)

---

## 2. Project Structure

```text
MenuLens/
├── backend/                    # Python API
│   ├── app/
│   │   ├── main.py             # FastAPI app, CORS, routers
│   │   ├── config.py           # Env settings
│   │   ├── core/               # constants, scoring
│   │   ├── models/             # Pydantic request/response models
│   │   ├── routers/            # health, restaurants, menus, recommend
│   │   ├── services/           # Business logic (menu, classify, recommend, LLM)
│   │   ├── middleware/         # Request logging
│   │   └── utils/              # hashing, normalize, llm_retry
│   └── seed/
│       ├── build_dish_templates.py   # CLI: USDA + MenuStat → templates
│       ├── seed_data.py              # Upsert templates/mappings to Supabase
│       ├── dish_taxonomy.json        # 76 dish groups + aliases
│       ├── nutrition_build/          # USDA client, MenuStat, stats, generator
│       └── source_data/              # menustat_2022.xlsx, README
│
├── frontend/                   # Next.js App Router
│   └── src/
│       ├── app/                # Pages (routes below)
│       ├── components/           # UI, ClassifiedMenuSections, MenuOverflow
│       └── lib/                # api.ts, types.ts, courses, classified-menu
│
├── supabase/
│   ├── schema.sql              # Full schema (fresh installs)
│   └── migrations/             # Incremental SQL for existing projects
│       ├── 001_add_meal_course.sql
│       └── 002_menu_item_classification.sql
│
├── docs/                       # Product & technical specs (25+ files)
├── .codex/                     # Codebase index & agent instructions
└── .env.example                # Env template
```

---

## 3. What Has Been Built

### 3.1 Restaurant & menu flow

| Feature | Status | Notes |
|--------|--------|-------|
| Restaurant search / create | Done | By state, city, name; shared DB |
| Multi-page menu upload | Done | Vision LLM OCR per page; merge + dedupe |
| Menu scan cache | Done | `menu_scan_cache` by image hash |
| Menu confirm & save | Done | User edits OCR; persist to `menus` + `menu_items` |
| Classify on save | Done | LLM/cache → `dish_group`, `meal_course`, calories stored on item |
| Restaurant menu view | Done | Horizontal course tabs; accordion per course |
| Save restaurant | Done | Only after new upload (`?review=1`); bookmark in `saved_restaurants` |
| Saved restaurants list | Done | Quick path to recommend |

### 3.2 Knowledge base (nutrition)

| Feature | Status | Notes |
|--------|--------|-------|
| Evidence-based dish templates | Done | 76 groups from USDA FDC + MenuStat |
| Build pipeline CLI | Done | `python -m seed.build_dish_templates` |
| Seed to Supabase | Done | `dish_templates` + optional `dish_name_mappings` |
| `dish_courses` lookup | Done | main, drink, dessert, appetizer, other |
| `meal_course` on templates | Done | Migration 001 |

### 3.3 Recommendation engine

| Feature | Status | Notes |
|--------|--------|-------|
| Goal-based scoring | Done | cutting, maintain, bulking, high_protein, under_calories, budget, filling |
| Dish classification | Done | Cache-first; LLM for unknown names |
| Calorie ranges from templates | Done | Never LLM-guessed |
| Combo builder | Done | main → drink → dessert → appetizer → other; 1 item/course; max 4 total |
| Top picks by course | Done | Max 3 per course, filtered by limits |
| Strict budget/calorie rules | Done | No suggest if nothing fits; no combo without fitting main |
| LLM explanation | Done | Skipped when no items fit; otherwise 2–4 sentences |
| Recommendation cache | Done | Keyed by restaurant, menu, goal, calorie/budget buckets |

### 3.4 Frontend pages

| Route | Purpose |
|-------|---------|
| `/` | Home — new restaurant vs saved |
| `/restaurants/new` | Search/create restaurant |
| `/restaurants/saved` | Saved list → recommend |
| `/menus/upload` | Upload 1–4 menu images |
| `/menus/confirm` | Review OCR → save & classify |
| `/restaurants/[id]/menu` | View menu by course tabs; Save result (new upload only) |
| `/recommend` | Goal + optional calories/budget |
| `/results` | Combo + top picks + explanation; ⋮ full menu |

### 3.5 Integrations & ops

| Item | Status |
|------|--------|
| OpenAI (gpt-4o-mini) text + vision | Done |
| Supabase Postgres + Storage (`menu-images`) | Done |
| Request logging middleware | Done |
| `.codex/` agent docs | Done |

### 3.6 Not in MVP / planned

- Compare restaurants, restaurant memory, full auth (user_id is localStorage UUID today)
- Redis cache (Postgres cache tables only)
- Update menu button (removed from UI temporarily)

---

## 4. Database Schema

### 4.1 Entity relationship (simplified)

```text
restaurants ──< menus ──< menu_items
     │              │
     │              └──< recommendation_cache
     │
     └──< saved_restaurants (per user_id)

dish_courses ──< dish_templates ──< dish_name_mappings
                      ▲
                      └── menu_items.dish_group (FK)

menu_scan_cache (standalone, by image_hash)
```

### 4.2 Tables

#### `restaurants`

Global shared restaurants.

| Column | Type | Description |
|--------|------|-------------|
| id | uuid PK | |
| name | text | Display name |
| normalized_name | text | For dedup lookup |
| city, state | text | Location |
| county | text | Optional |
| created_by_user_id | uuid | Optional; auth.users FK |
| created_at, updated_at | timestamptz | |

**Unique:** `(normalized_name, city, state)`

---

#### `menus`

Versioned menu per restaurant; one active at a time.

| Column | Type | Description |
|--------|------|-------------|
| id | uuid PK | |
| restaurant_id | uuid FK | |
| menu_version | int | Increments on re-upload |
| source_type | text | e.g. `manual_confirm`, `image_upload` |
| raw_text | text | OCR aggregate |
| normalized_text_hash | text | Dedup helper |
| image_hash | text | Link to scan cache |
| is_active | boolean | Only one active per restaurant |
| created_at, updated_at | timestamptz | |

---

#### `menu_items`

Dishes on a menu.

| Column | Type | Description |
|--------|------|-------------|
| id | uuid PK | |
| menu_id | uuid FK | |
| name | text | Dish name from menu |
| description | text | Optional |
| price | numeric(10,2) | Optional |
| category | text | OCR menu section (e.g. "Appetizers") |
| cuisine_type | text | Reserved |
| dish_group | text FK → dish_templates | Set at save time |
| meal_course | text FK → dish_courses | main, drink, dessert, … |
| calorie_min, calorie_max | int | From template at classify |
| classification_confidence | text | high / medium / low |
| created_at | timestamptz | |

*Columns `dish_group` … `classification_confidence` require migration 002.*

---

#### `dish_courses`

Lookup for high-level meal roles and combo order.

| code | label | combo_priority |
|------|-------|----------------|
| main | Main dish | 1 |
| drink | Drink | 2 |
| dessert | Dessert | 3 |
| appetizer | Appetizer | 4 |
| other | Other | 5 |

---

#### `dish_templates`

Nutrition knowledge base (~76 rows after build).

| Column | Type | Description |
|--------|------|-------------|
| id | uuid PK | |
| dish_group | text UNIQUE | e.g. `fried_rice`, `clear_soup` |
| meal_course | text FK | Default course for this group |
| calorie_min, calorie_max | int | Evidence-based range (p25–p90) |
| protein_score, fullness_score | int 1–5 | Scoring inputs |
| oil_risk, carb_risk | int 1–5 | Risk scores |
| confidence_default | text | Template confidence |
| reason | text | Human-readable note |
| created_at | timestamptz | |

---

#### `dish_name_mappings`

Cache: dish name → dish_group (avoid repeat LLM calls).

| Column | Type | Description |
|--------|------|-------------|
| id | uuid PK | |
| dish_name | text | Original name |
| normalized_dish_name | text UNIQUE | Normalized key |
| dish_group | text FK | |
| confidence | text | |
| source | text | `seed_build`, `llm`, etc. |
| created_at | timestamptz | |

---

#### `menu_scan_cache`

OCR cache before menu is confirmed.

| Column | Type | Description |
|--------|------|-------------|
| image_hash | text PK | SHA hash of image |
| normalized_text_hash | text | |
| menu_id | uuid FK | Set after confirm |
| ocr_result | jsonb | Parsed items + raw_text |
| created_at | timestamptz | |

---

#### `recommendation_cache`

Cached full recommend API response.

| Column | Type | Description |
|--------|------|-------------|
| id | uuid PK | |
| cache_key | text UNIQUE | restaurant + menu + goal + buckets |
| restaurant_id, menu_id | uuid FK | |
| goal_type | text | |
| result | jsonb | Full RecommendResponse |
| created_at | timestamptz | |

---

#### `saved_restaurants`

User bookmarks (MVP: client-generated `user_id` in localStorage).

| Column | Type | Description |
|--------|------|-------------|
| user_id | text | Part of PK |
| restaurant_id | uuid FK | Part of PK |
| label | text | Optional nickname |
| created_at | timestamptz | |

---

### 4.3 Storage (Supabase)

| Bucket | Purpose |
|--------|---------|
| `menu-images` | Uploaded menu photos `{restaurant_id}/{image_hash}.jpg` |

---

### 4.4 Migrations (existing DBs)

Run in order in Supabase SQL Editor if tables predate changes:

1. **`001_add_meal_course.sql`** — `dish_courses` table + `meal_course` on `dish_templates`
2. **`002_menu_item_classification.sql`** — classify columns on `menu_items`

Fresh installs: run `supabase/schema.sql` (includes all columns).

---

## 5. API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Health check |
| GET | `/restaurants/suggest` | Autocomplete restaurants |
| POST | `/restaurants/search` | Exact search |
| POST | `/restaurants/create` | New restaurant |
| POST | `/restaurants/save` | Bookmark for user |
| GET | `/restaurants/saved` | List saved |
| POST | `/menus/parse-page` | OCR one menu page |
| POST | `/menus/parse` | Confirm & save menu + classify |
| GET | `/menus/active` | Active menu with classified items |
| POST | `/recommend/menu` | Score, combo, explain |

Swagger: `http://localhost:8000/docs`

---

## 6. Key User Workflows

### New restaurant + menu

```text
Home → New restaurant → Upload menu (1–4 pages)
  → Confirm items → Save & classify (POST /menus/parse)
  → Restaurant menu (course tabs) → Save result
  → Recommend → Results
```

### Returning user

```text
Home → Saved restaurants → Recommend → Results
```

### Recommendation output (when budget/calories set)

- **Suggested combo:** up to 4 items, 1 per course, stops when limits exceeded
- **Top picks by course:** up to 3 fitting items per course
- **If nothing fits:** empty suggestions + fixed “no dishes meet your conditions” message
- **⋮ menu:** full menu grouped by course in a modal

---

## 7. Nutrition Build Pipeline (one-time)

```bash
cd backend
# Requires USDA_FDC_API_KEY + menustat_2022.xlsx in seed/source_data/
PYTHONPATH=. python -m seed.build_dish_templates
PYTHONPATH=. python -m seed.seed_data
```

Outputs: `dish_templates.generated.json`, `dish_name_mappings.generated.json`, evidence JSON.

See `docs/12-nutrition-data-pipeline.md` for full spec.

---

## 8. Environment Variables

| Variable | Where | Purpose |
|----------|-------|---------|
| `OPENAI_API_KEY` | backend | LLM |
| `OPENAI_MODEL`, `OPENAI_VISION_MODEL` | backend | Model names |
| `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` | backend | DB + storage writes |
| `CORS_ORIGINS` | backend | e.g. `http://localhost:3000` |
| `MENU_STORAGE_BUCKET` | backend | `menu-images` |
| `USDA_FDC_API_KEY` | backend | Template build only |
| `NEXT_PUBLIC_API_URL` | frontend | `http://localhost:8000` |
| `NEXT_PUBLIC_SUPABASE_*` | frontend | Optional direct Supabase |

---

## 9. Local Development

```bash
# Terminal 1 — API
cd backend && source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2 — Web
cd frontend && npm run dev
# → http://localhost:3000
```

---

## 10. Related Documentation

| Doc | Topic |
|-----|-------|
| `docs/00-overview.md` | Product overview |
| `docs/03-architecture.md` | System design |
| `docs/04-database-schema.md` | Schema detail |
| `docs/05-api-endpoints.md` | API reference |
| `docs/12-nutrition-data-pipeline.md` | Template build |
| `docs/features/06-recommendation-engine.md` | Recommend spec |

---

*Report generated to reflect MVP state through June 2025. Update this file when major features ship.*
