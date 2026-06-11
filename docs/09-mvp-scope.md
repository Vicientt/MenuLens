# 09 — MVP Scope

The first MVP should **not** build everything.

## MVP v1 MUST include

1. **Restaurant lookup/create** — user enters name + city + state; app checks DB.
2. **Menu upload** — user uploads a menu photo if the restaurant has no menu.
3. **OCR + menu parsing** — OCR extracts raw text; LangChain cleans into menu items.
4. **Dish template matching** — menu items map to dish groups.
5. **Recommendation engine** — app ranks dishes based on goal.
6. **Calorie range** — app gives a range, not an exact number.
7. **Explanation** — LLM explains why the top choice is better.
8. **Save restaurant/menu** — user can reuse the same restaurant later.

## MVP v1 should NOT include yet

- GPS
- Google Places
- exact calories
- payment
- full social feed
- advanced dish photo analysis
- LangGraph
- complex nutrition component calculator
- native mobile app
- real-time restaurant search

---

## MVP user flows

### New restaurant flow

```text
User opens app
→ clicks "Scan New Menu"
→ enters restaurant name, city, state
→ app checks database
→ restaurant not found
→ app creates restaurant
→ user uploads menu photo
→ OCR reads menu
→ LangChain parses menu items
→ user confirms menu
→ user chooses goal
→ recommendation engine ranks dishes
→ app returns top choices
```

### Existing restaurant flow

```text
User opens app
→ clicks "Saved Restaurants"
→ selects restaurant
→ app loads existing menu
→ user chooses goal
→ recommendation engine checks cache
→ if cached, return result
→ if not cached, compute recommendation
→ app returns top choices
```

### Compare restaurant flow

```text
User opens saved restaurants
→ filters by city/state
→ selects 2–5 restaurants
→ enters goal
→ app finds best order for each restaurant
→ app ranks restaurants
→ app returns where to go + what to order
```

---

## Final MVP checklist

Build these first:

```text
[ ] Supabase project
[ ] Database schema
[ ] Dish template seed data
[ ] Next.js frontend
[ ] FastAPI backend
[ ] Restaurant search/create endpoint
[ ] Menu upload endpoint
[ ] OCR pipeline
[ ] LangChain menu parser
[ ] Menu item confirmation UI
[ ] Recommendation engine
[ ] Explanation generator
[ ] Saved restaurant page
[ ] Recommendation result page
[ ] Basic cache tables
```

Do **not** build these yet:

```text
[ ] LangGraph
[ ] Google Places
[ ] payment
[ ] native mobile app
[ ] exact gram calorie calculator
[ ] full community/social features
[ ] dish photo adjustment
```
