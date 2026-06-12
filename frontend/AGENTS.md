# Frontend — MenuLens

Next.js App Router + TypeScript + Tailwind. Full conventions: `.codex/instructions/frontend.md`

## Quick rules

- API calls in `lib/api.ts`; types in `lib/types.ts`.
- Flow: restaurant lookup → menu upload if needed → confirm → recommend → results.
- Show calorie ranges, not exact numbers.
- Mobile-first; use shared UI from `components/ui.tsx`.

```bash
cd frontend && npm run dev
cd frontend && npm run lint && npm run build
```
