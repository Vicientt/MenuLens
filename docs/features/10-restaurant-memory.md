# Feature 10 — Restaurant Memory

## Purpose

This is the **future data moat**. At first the app uses generic dish templates; over time
it **learns each local restaurant's actual behavior**.

Example:

```text
Generic Pad Thai:        850–1300 calories
Pad Thai at Restaurant A: 1000–1450 calories
  (because users report large portion and oily style)
```

## User workflow

After a meal, the user gives quick feedback:

```text
Was the portion:  small / normal / large?
Was it oily:      low / medium / high?
Was the estimate: too low / about right / too high?
```

## Backend workflow

1. Save feedback to `community_reports`.
2. A daily job aggregates reports.
3. Update `restaurant_memory`.
4. Future estimates use the memory modifier (feeds into Feature 5).

## Tech stack

- Supabase Postgres
- Background cron job
- Python aggregation script

## Required data

Table `community_reports`:

```text
id
user_id
restaurant_id
menu_item_id
portion_size
oiliness
estimate_accuracy
created_at
```

Table `restaurant_memory`:

```text
restaurant_id
menu_item_id
portion_modifier
oil_modifier
confidence_score
num_reports
last_updated
```
