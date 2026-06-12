# MenuLens Documentation

> **MenuLens** is an *eating-out decision engine*: a web app that helps fitness-conscious
> students and young adults decide **where to eat** and **what to order** at local
> restaurants without nutrition labels — using menu image parsing, dish templates, calorie
> ranges, and goal-based recommendation.

This folder contains the full design of the project, split into focused documents so
each topic can be read, edited, and implemented independently.

---

## How to read these docs

If you are new to the project, read them in this order:

1. [`00-overview.md`](./00-overview.md) — What MenuLens is and the problem it solves.
2. [`01-users-and-use-cases.md`](./01-users-and-use-cases.md) — Who we build for and example queries.
3. [`02-product-modes.md`](./02-product-modes.md) — The two core product flows (Mode A & Mode B).
4. [`03-architecture.md`](./03-architecture.md) — Full system architecture and tech stack.
5. [`04-database-schema.md`](./04-database-schema.md) — All Postgres tables.
6. [`05-api-endpoints.md`](./05-api-endpoints.md) — FastAPI endpoint contract.
7. [`features/`](./features/README.md) — Detailed spec for each of the 10 features.
8. [`06-ai-and-langchain.md`](./06-ai-and-langchain.md) — Where LLM/LangChain fits (and why not LangGraph yet).
9. [`07-caching-and-optimization.md`](./07-caching-and-optimization.md) — Cost-saving and scaling rules.
10. [`08-build-roadmap.md`](./08-build-roadmap.md) — Foundations and build phases (0–8).
11. [`09-mvp-scope.md`](./09-mvp-scope.md) — MVP scope, user flows, and final checklist.
12. [`10-external-services.md`](./10-external-services.md) — API keys and third-party services.
13. [`11-theme-and-design.md`](./11-theme-and-design.md) — Visual design system: colors, typography, components, tokens.
14. [`12-nutrition-data-pipeline.md`](./12-nutrition-data-pipeline.md) — Reliable data sources and generated dish template pipeline.

---

## Document map

| File | Purpose |
| --- | --- |
| [`00-overview.md`](./00-overview.md) | Vision, problem statement, one-sentence pitches, why the project is strong. |
| [`01-users-and-use-cases.md`](./01-users-and-use-cases.md) | Target users, example user queries, example output. |
| [`02-product-modes.md`](./02-product-modes.md) | Mode A (saved restaurant) and Mode B (new menu) flows. |
| [`03-architecture.md`](./03-architecture.md) | Frontend, backend, DB, auth, storage, AI, image parsing, cache, hosting. |
| [`04-database-schema.md`](./04-database-schema.md) | Every table with columns and relationships. |
| [`05-api-endpoints.md`](./05-api-endpoints.md) | REST endpoints, request/response shapes. |
| [`features/`](./features/README.md) | One file per feature (Features 1–10). |
| [`06-ai-and-langchain.md`](./06-ai-and-langchain.md) | LLM responsibilities, prompt roles, LangGraph deferral. |
| [`07-caching-and-optimization.md`](./07-caching-and-optimization.md) | The 6 optimization rules and cache strategy. |
| [`08-build-roadmap.md`](./08-build-roadmap.md) | Foundations 1–6 and build phases 0–8. |
| [`09-mvp-scope.md`](./09-mvp-scope.md) | What is / is not in the MVP, user flows, checklist. |
| [`10-external-services.md`](./10-external-services.md) | Required vs optional external APIs and keys. |
| [`11-theme-and-design.md`](./11-theme-and-design.md) | Color palette, typography, component patterns, Tailwind/CSS tokens, accessibility. |
| [`12-nutrition-data-pipeline.md`](./12-nutrition-data-pipeline.md) | Reliable nutrition sources, evidence tables, and generated dish template pipeline. |

---

## Features at a glance

| # | Feature | Doc |
| --- | --- | --- |
| 1 | Restaurant Lookup / Creation | [features/01-restaurant-lookup.md](./features/01-restaurant-lookup.md) |
| 2 | Menu Upload & OpenAI Vision Parse | [features/02-menu-upload-ocr.md](./features/02-menu-upload-ocr.md) |
| 3 | Dish Classification | [features/03-dish-classification.md](./features/03-dish-classification.md) |
| 4 | Dish Templates | [features/04-dish-templates.md](./features/04-dish-templates.md) |
| 5 | Calorie Range Estimator | [features/05-calorie-estimator.md](./features/05-calorie-estimator.md) |
| 6 | Recommendation Engine | [features/06-recommendation-engine.md](./features/06-recommendation-engine.md) |
| 7 | Explanation Generator | [features/07-explanation-generator.md](./features/07-explanation-generator.md) |
| 8 | Saved Restaurants | [features/08-saved-restaurants.md](./features/08-saved-restaurants.md) |
| 9 | Compare Saved Restaurants | [features/09-compare-restaurants.md](./features/09-compare-restaurants.md) |
| 10 | Restaurant Memory | [features/10-restaurant-memory.md](./features/10-restaurant-memory.md) |
