# Feature 1 — Restaurant Lookup / Restaurant Creation

## Purpose

Tránh việc user upload menu rồi mới phát hiện restaurant đã tồn tại trong database.
Feature này giúp **reuse data cũ** và **giảm API cost**. This enforces the
"search first, scan second" rule.

## User workflow

1. User chooses **"Scan New Menu"**.
2. User enters:
   - restaurant name
   - city
   - state
   - county (optional)
3. App searches the database.
4. If found:
   - show the matching restaurant.
   - ask "Is this the restaurant?"
5. If user confirms → use the existing restaurant.
6. If not found → create a new restaurant.
7. Only then upload a menu if needed.

## Backend workflow

1. Normalize restaurant name.
2. Query `restaurants` table on `normalized_name + city + state`.
3. Return possible match.
4. If confirmed → return `restaurant_id`.
5. If new → create a `restaurants` row.

## Tech stack

- **Frontend:** Next.js form
- **Backend:** FastAPI endpoint (`/restaurants/search`, `/restaurants/create`)
- **Database:** Supabase Postgres
- **Matching logic:** simple normalized exact match for MVP

## Required data

Table `restaurants`:

```text
id
name
normalized_name
city
state
county
created_by_user_id
created_at
updated_at
```

MVP does **not** need GPS, Google Places, or complex fuzzy search — just
`name + city + state`.
