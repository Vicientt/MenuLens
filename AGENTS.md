# AGENTS.md — MenuLens

Guidance for AI agents working in this repository. Keep changes consistent with the
design in [`docs/`](./docs/README.md).

## What this project is

MenuLens is an **eating-out decision engine**: a web app that recommends *where to eat*
and *what to order* at local restaurants without nutrition labels, using menu OCR, dish
templates, calorie ranges, and goal-based recommendation. Full spec lives in `docs/`.

## Tech stack

- **Frontend:** Next.js + TypeScript + Tailwind CSS + shadcn/ui → `frontend/`
- **Backend:** FastAPI + Python → `backend/`
- **Database/Auth/Storage:** Supabase (Postgres)
- **AI:** LangChain + OpenAI (`gpt-4o-mini` default)
- **OCR / menu parse:** OpenAI Vision (cloud — no local Tesseract)
- **Hosting:** Vercel (FE), Google Cloud Run (BE), Supabase (DB)

## Core architectural rule (do not violate)

```text
Backend code:      decides scoring, ranking, calorie ranges, cache, DB logic.
LLM / LangChain:   only parses messy text and generates natural language.
```

The LLM must **never** invent calorie numbers and **never** decide the ranking. Calorie
estimates come from `dish_templates` ranges, not from the model guessing.

## Hard constraints for the MVP

- ❌ Do **not** add LangGraph — the MVP flow is linear.
- ❌ Do **not** add GPS / Google Places / payment / native mobile / exact-gram calorie calc.
- ✅ Always "search restaurant first, scan menu second" (DB is free, OCR/LLM costs money).
- ✅ Only call the LLM for **unknown** dishes; cache the mapping in `dish_name_mappings`.
- ✅ Hash menu images (`image_hash`) and menu text (`normalized_text_hash`) before re-processing.

## Conventions

- Recommendation logic = deterministic Python functions: `classify_dish()`,
  `estimate_calorie_range()`, `score_item()`, `rank_items()`.
- Give calorie **ranges + confidence**, never a single exact number.
- Keep secrets in `.env` (git-ignored); never commit real API keys.

## Git / Commits

- ❌ Never let Cursor (or any AI agent) appear as a contributor. Do **not** add a
  `Co-authored-by: Cursor <cursoragent@cursor.com>` (or similar) trailer to any commit.
- ✅ Commits must be authored and committed only by the repo owner's git identity.
- If the environment auto-injects a `Co-authored-by` trailer, strip it before finishing
  (e.g. rewrite the message with `git commit-tree`), then verify with:

```bash
git log -1 --format='%an <%ae>%n%cn <%ce>%n%B'   # must show NO Co-authored-by line
```

## Commands

```bash
# Backend (FastAPI)
cd backend && uvicorn app.main:app --reload     # dev server
cd backend && pytest                             # tests

# Build dish_templates from USDA + MenuStat (one-time, before seed)
cd backend && PYTHONPATH=. python -m seed.build_dish_templates
# Setup: backend/seed/source_data/README.md

# Seed Supabase (requires generated JSON from build step)
cd backend && PYTHONPATH=. python -m seed.seed_data

# Frontend (Next.js)
cd frontend && npm run dev                        # dev server
cd frontend && npm run build && npm run lint      # build + lint
```

## Where to look

- Product & features → `docs/features/`
- Database schema → `docs/04-database-schema.md`
- API contract → `docs/05-api-endpoints.md`
- Caching rules → `docs/07-caching-and-optimization.md`
- MVP scope → `docs/09-mvp-scope.md`

## Codex (`.codex/`)

Codex reads this file plus nested `AGENTS.md` files (`backend/`, `frontend/`). For deeper routing:

| Resource | Path |
| --- | --- |
| Codebase map | `.codex/codebase_index.md` |
| Backend conventions | `.codex/instructions/backend.md` |
| Frontend conventions | `.codex/instructions/frontend.md` |
| Feature / bug work | `.codex/workflows/Developer.workflow` |
| Doc updates after code | `.codex/workflows/Doc_Updater.workflow` |

Before broad exploration, read `.codex/codebase_index.md`. Skip it when the relevant files are already obvious.

## Cursor (`.cursor/`)

Scoped rules for Cursor IDE:

- `backend/**/*.py` → `.cursor/rules/backend.mdc`
- `frontend/**/*.{ts,tsx}` → `.cursor/rules/frontend.mdc`

Keep `.cursor/rules/` and `.codex/instructions/` in sync when conventions change.
