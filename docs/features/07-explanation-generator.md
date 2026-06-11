# Feature 7 — Explanation Generator

## Purpose

After ranking, the app explains the result in natural language.

Example output:

```text
For cutting, Tom Yum + Som Tam + half rice is a better choice because it gives high
volume with lower oil and carb risk. Pad Thai is not bad food, but today it is less
ideal because fried noodles, oil, peanuts, and sweet sauce can push calories over 1000
quickly.
```

## Workflow

1. Backend sends the ranked result to the LLM.
2. LLM receives:
   - user goal
   - top choices
   - calorie ranges
   - reason codes
   - avoid list
3. LLM generates a concise explanation.

> The LLM only writes language. It does **not** decide ranking or invent calorie numbers.

## Tech stack

- LangChain prompt template
- Gemini Flash-Lite / Gemini Flash
- FastAPI

## Required base — reason codes from the recommendation engine

```text
soup_based
high_volume
low_oil
fried_noodle
large_rice_portion
coconut_milk
sauce_uncertainty
```

The recommendation engine emits these codes; the explanation generator turns them into
human-readable text.
