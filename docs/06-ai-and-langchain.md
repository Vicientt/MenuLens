# 06 — AI & LangChain

## Where LangChain fits

LangChain **is** useful in the MVP. Use it for:

1. OCR text cleanup
2. Structured menu JSON extraction
3. Unknown dish classification
4. Explanation generation
5. Order script generation
6. Optional retrieval from a dish-template knowledge base

## The separation of concerns

LangChain should **not** decide everything.

```text
LLM / LangChain:   understands messy text and generates language.
Backend code:      calculates score, ranking, cache, database logic.
```

This is the single most important architectural rule of the project. The LLM never
invents calorie numbers and never decides the ranking.

---

## Why NOT LangGraph in the MVP

The MVP workflow is mostly **linear**:

```text
restaurant check → menu upload → OCR → parse → classify → recommend → explain
```

This is handled fine by normal backend functions + LangChain. Avoiding LangGraph
prevents over-engineering.

LangGraph becomes useful **later**, when the app supports:

```text
multi-restaurant planning
missing menus
pause/resume user upload
human-in-the-loop
multi-step stateful sessions
```

For now:

```text
LangChain: yes
LangGraph: later
```

---

## When the LLM is (and isn't) called

| Situation | LLM called? |
| --- | --- |
| Known dish (`Pad Thai → fried_noodle`) | ❌ No — use `dish_name_mappings` |
| Unknown dish (`Khao Soi`) | ✅ Once, then save the mapping |
| Every dish on a menu | ❌ Never call per-dish blindly |
| OCR text cleanup / structured parse | ✅ Yes (cached by text hash) |
| Explanation / order script | ✅ Yes (cached by recommendation key) |

See [`07-caching-and-optimization.md`](./07-caching-and-optimization.md) for the cache
rules that keep LLM usage minimal.
