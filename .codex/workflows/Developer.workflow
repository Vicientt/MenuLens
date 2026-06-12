# Developer Workflow — MenuLens

Role: Implement features, fix bugs, refactor within MVP scope.
Route here for: API changes, service logic, frontend pages, schema updates, LLM integration fixes.

## Before coding

1. Read root `AGENTS.md` (core architectural rule).
2. Read `.codex/codebase_index.md` — open only relevant files.
3. For backend work, read `.codex/instructions/backend.md`.
4. For frontend work, read `.codex/instructions/frontend.md`.
5. Check `docs/features/` and `docs/09-mvp-scope.md` if the task touches product scope.

## Implementation rules

- **Small diffs** — match existing style; no drive-by refactors.
- **Deterministic recommend** — scoring/ranking/calories stay in Python (`core/scoring.py`, `calorie_service.py`).
- **LLM boundaries** — parse menu, classify unknown dishes, write explanation only.
- **Cache first** — `menu_scan_cache`, `dish_name_mappings`, `recommendation_cache`.
- **Secrets** — `.env` only; update `.env.example` when adding env vars.
- **Docs** — update `docs/05-api-endpoints.md` when adding/changing endpoints.

## Typical change paths

| Change | Touch |
| --- | --- |
| New API endpoint | `models/` → `services/` → `routers/` → `frontend/lib/api.ts` → page |
| Scoring rule | `core/scoring.py` + tests if present |
| New dish group | `backend/seed/dish_templates.json` + re-seed |
| Menu upload UX | `frontend/src/app/menus/upload/page.tsx`, `lib/menu-merge.ts` |

## Verify

```bash
# Backend
cd backend && source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend && npm run dev
cd frontend && npm run lint && npm run build
```

## Report back

List files changed, commands run, and any assumptions. Do not commit unless the user asks.

## Out of scope (MVP)

LangGraph, GPS/Google Places, exact-gram calories, native mobile, payment flows.
