# Feature 8 — Saved Restaurants

## Purpose

User không muốn upload lại menu mỗi lần. A saved restaurant has a stored menu and a
recommendation cache, enabling the cheap **Mode A** flow.

## User workflow

1. User saves a restaurant after scanning its menu.
2. The saved list shows:
   - restaurant name
   - city
   - state
   - menu last updated
3. User can pick a saved restaurant later.
4. App uses the existing menu (no OCR, minimal LLM).

## Tech stack

- Supabase Auth
- Supabase Postgres
- Next.js saved-restaurant page

## Required data

Table `saved_restaurants`:

```text
user_id
restaurant_id
created_at
label
```
