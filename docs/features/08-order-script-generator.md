# Feature 8 — Order Script Generator

## Purpose

User có thể biết món nào nên gọi nhưng không biết **modify order** thế nào. App tạo câu
order sẵn:

```text
"Can I get the basil chicken with half rice, sauce light, and extra vegetables if
possible?"
```

## Workflow

1. User selects a recommended dish.
2. App detects calorie drivers:
   - rice
   - noodles
   - oil
   - sauce
   - fried protein
3. LLM generates a polite order sentence.

## Tech stack

- LangChain
- Gemini Flash-Lite
- Prompt template
- FastAPI endpoint

## Required base — modification rules

```text
rice_plate    → half rice
fried_noodle  → sauce light, extra protein if possible
curry         → half rice, sauce/curry on side if possible
bowl          → half rice, extra veggies, light sauce
sandwich      → light mayo/sauce
```

These deterministic rules feed the LLM so the generated sentence is grounded, not
hallucinated.
