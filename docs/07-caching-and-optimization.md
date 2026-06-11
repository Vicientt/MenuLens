# 07 — Caching & Optimization

The cost model: **database/cache is nearly free; OCR + LLM + image processing cost
money.** These six rules keep the app cheap and scalable.

---

## Rule 1 — Never call AI if the database/cache can answer

For a saved restaurant:

```text
Use saved menu
Use dish template
Use cached recommendation
```

No OCR. Minimal LLM.

## Rule 2 — Hash every uploaded menu image

If `image_hash` exists:

```text
return existing parsed menu   (avoid OCR and LLM)
```

## Rule 3 — Hash normalized menu text

Different images of the same menu may produce the same text. If
`normalized_text_hash` exists:

```text
reuse parsed menu_items
```

## Rule 4 — Cache recommendation by goal bucket

Cache key:

```text
restaurant_id
menu_version
goal_type
calorie_bucket
budget_bucket
```

Example:

```text
White Lotus Thai
menu_v2
cutting
800-1000 calories
under $20
```

If another user asks the same thing → reuse the result.

## Rule 5 — LLM only handles uncertain cases

Known dish → no LLM:

```text
Pad Thai → fried_noodle
```

Unknown dish → use LLM once, save mapping:

```text
Khao Soi  → (LLM) → noodle_soup  → saved to dish_name_mappings
```

## Rule 6 — Start with Postgres cache, add Redis later

```text
MVP:    recommendation_cache table, menu_scan_cache table
Later:  Upstash Redis, Cloudflare KV
```

---

## Cache tables summary

| Table | Avoids | Keyed by |
| --- | --- | --- |
| `menu_scan_cache` | Re-running OCR / LLM parse | `image_hash`, `normalized_text_hash` |
| `dish_name_mappings` | Re-classifying dishes | `normalized_dish_name` |
| `recommendation_cache` | Re-computing recommendations | restaurant + menu_version + goal bucket |

These are introduced in **Phase 8: Optimization** (see
[`08-build-roadmap.md`](./08-build-roadmap.md)), plus rate limits.
