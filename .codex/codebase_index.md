# MenuLens — Codebase Index

Use this file before broad exploration. Jump to the smallest relevant area first.

## Repo layout

```text
MenuLens/
├── AGENTS.md              # Root agent rules (Cursor + Codex)
├── .cursor/rules/         # Cursor-scoped rules (backend, frontend)
├── .codex/                # Codex workflows + extended instructions
├── backend/               # FastAPI API + recommendation engine
├── frontend/              # Next.js web app
├── docs/                  # Product & technical spec
├── supabase/schema.sql    # Postgres schema (run in Supabase SQL Editor)
└── backend/seed/          # dish_templates + dish_name_mappings seed data
```

## Backend (`backend/app/`)

| Area | Path | Notes |
| --- | --- | --- |
| Entry | `main.py` | FastAPI app, CORS, routers, startup logs |
| Config | `config.py` | Env: `OPENAI_*`, `SUPABASE_*`, CORS |
| DB client | `db/supabase_client.py` | Supabase service-role client |
| Routers | `routers/` | `restaurants`, `menus`, `recommend`, `health` |
| Services | `services/` | Business logic — start here for features |
| Scoring | `core/scoring.py` | **Deterministic** ranking — not LLM |
| Constants | `core/constants.py` | Goal types, reason codes |
| Models | `models/` | Pydantic request/response shapes |
| LLM | `services/llm.py` | LangChain `ChatOpenAI` (text + vision) |
| LLM retry | `utils/llm_retry.py` | Rate-limit retry wrapper |

### Service map

| Service | File | Responsibility |
| --- | --- | --- |
| Restaurants | `restaurant_service.py` | Search, suggest, create, save/list saved |
| Menus | `menu_service.py` | Vision parse, cache, confirm/save menu items |
| Classify | `classify_service.py` | Map dish name → `dish_group` (cache-first) |
| Calorie | `calorie_service.py` | Lookup `dish_templates` ranges |
| Recommend | `recommend_service.py` | Orchestrate classify → score → rank → explain |
| Explain | `explain_service.py` | LLM natural-language summary only |

### API routes (prefix)

- `GET /health`
- `GET/POST /restaurants/*` — suggest, search, create, save, saved
- `GET /menus/active` — view saved menu for a restaurant
- `POST /menus/parse-page` — parse one menu image (multi-page flow)
- `POST /menus/parse` — confirm merged items → DB
- `POST /recommend/menu` — goal-based recommendation

## Frontend (`frontend/src/`)

| Area | Path | Notes |
| --- | --- | --- |
| API client | `lib/api.ts` | Typed fetch wrappers |
| Types | `lib/types.ts` | Mirror backend shapes |
| Menu merge | `lib/menu-merge.ts` | Multi-page dedupe before confirm |
| UI primitives | `components/ui.tsx` | Button, Card, PageShell, Input |
| Home | `app/page.tsx` | Entry: new vs saved restaurant |
| New restaurant | `app/restaurants/new/page.tsx` | State combobox + live suggest |
| Saved | `app/restaurants/saved/page.tsx` | Saved list |
| View menu | `app/restaurants/[restaurantId]/menu/page.tsx` | Read-only menu display |
| Upload | `app/menus/upload/page.tsx` | Multi-page image parse |
| Confirm | `app/menus/confirm/page.tsx` | Edit parsed items → save |
| Recommend | `app/recommend/page.tsx` | Goal + constraints input |
| Results | `app/results/page.tsx` | Best / okay / avoid + explanation |

## Data & knowledge base

| Table | Purpose |
| --- | --- |
| `restaurants` | Shared restaurant directory |
| `menus` / `menu_items` | Active menu per restaurant |
| `dish_templates` | 15 MVP dish groups + calorie ranges + scores |
| `dish_name_mappings` | Cache: dish name → dish_group |
| `menu_scan_cache` | Cache: image hash → parsed JSON |
| `recommendation_cache` | Cache: recommend results by key |
| `saved_restaurants` | Per-user saved places (MVP: localStorage user id) |

Seed: `backend/seed/dish_templates.json`, `dish_name_mappings.json` → `python -m seed.seed_data`

## Docs to read by task

| Task | Read first |
| --- | --- |
| New feature scope | `docs/09-mvp-scope.md`, relevant `docs/features/*.md` |
| API change | `docs/05-api-endpoints.md` |
| LLM usage | `docs/06-ai-and-langchain.md`, `AGENTS.md` core rule |
| Caching | `docs/07-caching-and-optimization.md` |
| DB change | `docs/04-database-schema.md`, `supabase/schema.sql` |

## Non-negotiables (short)

- Backend decides ranking and calorie **ranges**; LLM parses/classifies/explains only.
- Cache before LLM/OCR (`image_hash`, `dish_name_mappings`, `recommendation_cache`).
- Search restaurant first; scan menu only when needed.
