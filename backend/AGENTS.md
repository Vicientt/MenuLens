# Backend — MenuLens

FastAPI + Supabase + LangChain (OpenAI). Full conventions: `.codex/instructions/backend.md`

## Quick rules

- Ranking and calorie **ranges** are deterministic Python — never LLM.
- LLM only: menu vision parse, unknown dish classify, recommendation explanation.
- Cache before LLM: `dish_name_mappings`, `menu_scan_cache`.
- Pydantic models in `models/`; logic in `services/`; thin `routers/`.

```bash
cd backend && uvicorn app.main:app --reload --port 8000
cd backend && PYTHONPATH=. python -m seed.seed_data
```
