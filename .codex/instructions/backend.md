# Backend Conventions (FastAPI)

Scope: `backend/**/*.py`

## Recommendation must stay deterministic

The recommendation brain is plain Python, not the LLM. Calorie numbers come from
`dish_templates`, never from a model guess.

```python
# ❌ BAD — asking the LLM for a number
calories = llm.invoke(f"How many calories in {item.name}?")

# ✅ GOOD — deterministic lookup + range
group = classify_dish(item.name)          # cache-first, LLM only if unknown
cmin, cmax, conf = estimate_calorie_range(group, restaurant_id)
```

## Call the LLM only when necessary

- Known dish → read `dish_name_mappings`, no LLM.
- Unknown dish → LLM once, then persist the mapping.
- Hash images/text and check cache tables before vision parse or LLM parsing.
- Use `get_text_llm()` for classify/explain; `get_vision_llm()` for menu images.
- Wrap LLM calls with `invoke_with_retry()` from `utils/llm_retry.py`.

## LangChain usage in this repo

| Use case | Module | Pattern |
| --- | --- | --- |
| Menu image parse | `menu_service.py` | `with_structured_output(ParsedMenu)` + `HumanMessage` with image |
| Unknown dish | `classify_service.py` | `with_structured_output(DishClassification)` |
| Explanation | `explain_service.py` | `llm.invoke()` free text only |

## API & errors

- Validate request/response bodies with Pydantic models in `models/`.
- On menu-parse failure, return a clear error; frontend may let the user edit manually.
- Read secrets from environment variables (`config.py`); never hardcode keys.
- Log via `logging_config.get_logger()` — avoid print.

## File placement

- New endpoints → `routers/` + thin handler; logic in `services/`.
- Shared pure logic → `core/` (scoring) or `utils/`.
- Do not add LangGraph or agent frameworks for MVP.
