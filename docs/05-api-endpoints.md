# 05 — API Endpoints

Backend is **FastAPI**. These are the MVP endpoints.

## MVP endpoint list

```text
GET  /health
POST /restaurants/search
POST /restaurants/create
POST /menus/upload
POST /menus/parse
POST /recommend/menu
```

---

## `GET /health`

Liveness/readiness check. Returns `200 OK`.

## `POST /restaurants/search`

Search the DB before any scan (the "search first" rule).

```jsonc
// request
{ "name": "White Lotus Thai", "city": "Irvine", "state": "CA", "county": null }

// response
{ "match": { "restaurant_id": "...", "name": "...", "has_active_menu": true } }
// or
{ "match": null }
```

Backend: normalize name → query `restaurants(normalized_name, city, state)` → return
possible match.

## `POST /restaurants/create`

Create a new restaurant row when no match is confirmed.

```jsonc
{ "name": "...", "city": "...", "state": "...", "county": null }
// → { "restaurant_id": "..." }
```

## `POST /menus/upload`

Receive a menu image, hash it, and store it.

- generate `image_hash`
- check `menu_scan_cache` → reuse parsed menu if hit
- otherwise store image and queue OCR

## `POST /menus/parse`

Run OCR → LangChain cleanup → structured `menu_items` → save to DB.

- on parser failure: return raw OCR text so the user can manually edit menu items.

## `POST /recommend/menu`

Core endpoint. Input restaurant/menu + goal, output ranked dishes + explanation.

```jsonc
// request
{ "restaurant_id": "...", "menu_version": 2, "goal": "cutting",
  "calories_left": 900, "budget": 20 }

// response
{
  "best": [ { "order": "Tom Yum + Som Tam + half rice",
              "calorie_min": 550, "calorie_max": 800, "reason_codes": ["soup_based","high_volume","low_oil"] } ],
  "okay": [ ... ],
  "avoid": [ ... ],
  "explanation": "For cutting, ..."
}
```

Backend flow: load `menu_items` → classify each → estimate calorie range → score → sort
→ generate explanation with LLM → save to `recommendation_cache`.

---

## Endpoints added in later phases

| Phase | Endpoints (illustrative) |
| --- | --- |
| Saved restaurants | `POST /restaurants/save`, `GET /restaurants/saved` |
| Compare restaurants | `POST /recommend/compare` |
| Feedback / memory | `POST /feedback`, plus a cron aggregation job |
