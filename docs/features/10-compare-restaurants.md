# Feature 10 — Compare Saved Restaurants

## Purpose

Nếu user có nhiều quán để chọn, app không chỉ recommend món trong một quán — app chọn
**quán tốt nhất** cho goal hôm nay.

## User workflow

1. User opens **"Compare Saved Restaurants"**.
2. User filters by city/state manually.
3. User selects 2–5 restaurants.
4. User inputs the goal.
5. App finds the best order in each restaurant.
6. App ranks the restaurants.

Example output:

```text
Best tonight:
1. Pho House
   Order: Pho Tai, less noodles, extra beef
   Estimate: 700–950 calories

2. Thai Grille
   Order: Tom Yum + Som Tam + half rice
   Estimate: 600–850 calories

Not ideal:
Korean BBQ
Reason: hard to control rice, sauces, banchan, and portions.
```

## Backend workflow

1. Receive `restaurant_ids` and goal.
2. For each restaurant:
   - load the active menu
   - check `recommendation_cache`
   - if cache miss → run the recommendation engine
3. Compare the best order from each restaurant.
4. Return the restaurant ranking.

## Tech stack

- FastAPI
- Supabase Postgres
- Recommendation engine (Feature 6)
- Recommendation cache
- Optional later: Redis

## Required base

- `saved_restaurants`
- `menus`
- `menu_items`
- `recommendation_cache`
- `dish_templates`
