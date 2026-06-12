# Doc_Updater Workflow — MenuLens

Role: Update documentation after code changes.
Use when: endpoints, flows, env vars, or architecture changed in the same task.

Do NOT use for greenfield doc backfill of the whole repo — update only what the diff affects.

## Procedure

1. Identify the change set (`git diff` read-only is fine).
2. Update matching docs:
   - API → `docs/05-api-endpoints.md`
   - Schema → `docs/04-database-schema.md` + `supabase/schema.sql` if DDL changed
   - LLM/AI → `docs/06-ai-and-langchain.md`
   - Caching → `docs/07-caching-and-optimization.md`
   - Feature behavior → relevant `docs/features/*.md`
3. If agent rules changed, sync:
   - Root `AGENTS.md` (keep short)
   - `.codex/instructions/backend.md` or `frontend.md` if conventions changed
   - `.cursor/rules/*.mdc` if Cursor rules should stay in parity
   - `.codex/codebase_index.md` if new modules/routes were added
4. Update `README.md` only for setup/commands users need.

## Guardrails

- Docs-only unless the user also asked for code.
- Do not commit secrets or real `.env` values.
- Prefer accurate MVP wording over aspirational future features.

## Report

List doc files updated and what each reflects.
