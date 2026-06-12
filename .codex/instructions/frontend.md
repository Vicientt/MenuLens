# Frontend Conventions (Next.js)

Scope: `frontend/**/*.{ts,tsx}`

## Stack

Next.js (App Router) + TypeScript + Tailwind CSS. Mobile-first — users scan menus on phones.

## Component patterns

- Functional components only; extract reusable logic into custom hooks when needed.
- Keep API calls in `lib/api.ts`, not inline in page components.
- Mirror backend Pydantic shapes with types in `lib/types.ts`.
- Use `PageShell`, `Button`, `Card`, `Input` from `components/ui.tsx`.

## Product flow to respect

Restaurant info → DB check → menu upload (only if needed) → confirm items → goal input → results.

Never prompt for menu upload before restaurant lookup runs.

## Multi-page menu upload

- Copy `FileList` to `Array.from(files)` immediately on file select.
- Do not reset `<input type="file">` until parsing finishes.
- Disable file input while `loading`.
- Append pages with functional `setPages(prev => [...prev, page])`.
- Merge with `lib/menu-merge.ts` before confirm.

## UX rules

- Show calorie **ranges + confidence**, never a single exact number.
- After OCR/vision parse, always let the user confirm/edit items before recommending.

```tsx
// ✅ Range, not a fake exact number
<p>Estimated: {item.calorie_min}–{item.calorie_max} cal · {item.confidence}</p>
```

## Env

Frontend reads `NEXT_PUBLIC_API_URL`, Supabase public keys from `frontend/.env.local`.
