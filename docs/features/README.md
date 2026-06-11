# Features

Each feature has its own spec file with: **purpose**, **user workflow**, **backend
workflow**, **tech stack**, and **required data/tables**.

| # | Feature | Doc | In MVP? |
| --- | --- | --- | --- |
| 1 | Restaurant Lookup / Creation | [01-restaurant-lookup.md](./01-restaurant-lookup.md) | ✅ |
| 2 | Menu Upload & OCR | [02-menu-upload-ocr.md](./02-menu-upload-ocr.md) | ✅ |
| 3 | Dish Classification | [03-dish-classification.md](./03-dish-classification.md) | ✅ |
| 4 | Dish Templates | [04-dish-templates.md](./04-dish-templates.md) | ✅ |
| 5 | Calorie Range Estimator | [05-calorie-estimator.md](./05-calorie-estimator.md) | ✅ |
| 6 | Recommendation Engine | [06-recommendation-engine.md](./06-recommendation-engine.md) | ✅ |
| 7 | Explanation Generator | [07-explanation-generator.md](./07-explanation-generator.md) | ✅ |
| 8 | Saved Restaurants | [08-saved-restaurants.md](./08-saved-restaurants.md) | ✅ |
| 9 | Compare Saved Restaurants | [09-compare-restaurants.md](./09-compare-restaurants.md) | ➖ later phase |
| 10 | Restaurant Memory | [10-restaurant-memory.md](./10-restaurant-memory.md) | ➖ later phase (data moat) |

## Dependency order

```text
Feature 1 (restaurant) ─► Feature 2 (menu/OCR) ─► Feature 3 (classify)
                                                       │
                          Feature 4 (templates) ───────┤
                                                       ▼
                                       Feature 5 (calorie range)
                                                       ▼
                                       Feature 6 (recommendation) ─► Feature 7 (explain)
Feature 8 (saved) ─► Feature 9 (compare)
Feature 10 (memory) refines Feature 5 over time
```
