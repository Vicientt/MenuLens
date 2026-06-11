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
| 8 | Order Script Generator | [08-order-script-generator.md](./08-order-script-generator.md) | ➖ nice-to-have |
| 9 | Saved Restaurants | [09-saved-restaurants.md](./09-saved-restaurants.md) | ✅ |
| 10 | Compare Saved Restaurants | [10-compare-restaurants.md](./10-compare-restaurants.md) | ➖ later phase |
| 11 | Restaurant Memory | [11-restaurant-memory.md](./11-restaurant-memory.md) | ➖ later phase (data moat) |

## Dependency order

```text
Feature 1 (restaurant) ─► Feature 2 (menu/OCR) ─► Feature 3 (classify)
                                                       │
                          Feature 4 (templates) ───────┤
                                                       ▼
                                       Feature 5 (calorie range)
                                                       ▼
                                       Feature 6 (recommendation) ─► Feature 7 (explain)
                                                                          └─► Feature 8 (order script)
Feature 9 (saved) ─► Feature 10 (compare)
Feature 11 (memory) refines Feature 5 over time
```
