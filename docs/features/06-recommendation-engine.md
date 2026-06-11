# Feature 6 — Recommendation Engine

## Purpose

This is the **core product**. App không chỉ estimate calories, mà recommend món nào nên
gọi.

## User workflow

1. User selects restaurant/menu.
2. User enters goal:
   - cutting
   - maintain
   - bulking
   - high protein
   - under calories
   - budget
   - filling
3. App ranks dishes.
4. App returns:
   - best orders
   - okay choices
   - avoid today
   - explanation

## Backend workflow

1. Load `menu_items`.
2. For each item:
   - classify `dish_group`
   - get calorie range
   - get risk scores
   - compute recommendation score
3. Sort by score.
4. Generate explanation with LLM (Feature 7).
5. Save result to `recommendation_cache`.

## Scoring logic

**Cutting**

```text
score = protein_score + fullness_score - calorie_risk - oil_risk - carb_risk
```

**High protein**

```text
score = protein_score * 2 + fullness_score - calorie_risk
```

**Budget**

```text
score = price_score + fullness_score + calorie_fit_score
```

**Bulking**

```text
score = protein_score + calorie_density + fullness_score
```

## Tech stack

- **Backend:** Python / FastAPI
- **Recommendation logic:** deterministic Python functions
- **LLM:** Gemini via LangChain — **only for explanation**
- **Database:** Supabase Postgres
- **Cache:** `recommendation_cache` table first, Redis later

## Important architectural rule

> The LLM should **not** be the brain of recommendation.

```text
Backend scoring decides ranking.
LLM explains ranking.
```

## Core functions to build

```text
classify_dish()
estimate_calorie_range()
score_item()
rank_items()
```

No LangGraph needed (see [`../06-ai-and-langchain.md`](../06-ai-and-langchain.md)).
