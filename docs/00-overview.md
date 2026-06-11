# 00 — Overview

## What is MenuLens?

**MenuLens** là một web app giúp người dùng chọn món khi ăn ngoài dựa trên mục tiêu cá nhân (goal), ví dụ:

- giảm mỡ / calorie deficit
- tăng cơ / high protein
- ăn no nhưng không vượt calories
- budget dưới một mức nhất định
- tránh món quá nhiều dầu, sauce, carb ẩn

## The problem

Người dùng hay ăn ở local restaurants như Thai, Vietnamese, Korean, Chinese, Indian,
Mexican, food trucks hoặc quán nhỏ — nhưng các quán này **thường không có nutrition
facts**. User không biết món nào hợp goal, món nào nhìn bình thường nhưng thực ra rất
nhiều calories.

## What MenuLens is NOT

- ❌ Not a delivery app
- ❌ Not Yelp
- ❌ Not MyFitnessPal
- ❌ Not a generic nutrition chatbot

MenuLens is an **eating-out decision engine**. It answers two questions:

1. **Tôi đang ở quán này, nên gọi món gì?** *(I'm at this restaurant — what should I order?)*
2. **Tôi có nhiều quán để chọn, nên đi đâu và gọi món gì?** *(I have several restaurants — where should I go and what should I order?)*

---

## Why this project is strong

This is **not** a generic AI wrapper. It has:

1. **Real user pain** — people want to eat out without destroying fitness goals.
2. **Clear B2C audience** — students, young adults, gym beginners, people cutting/bulking.
3. **Practical workflow** — user scans a menu or picks a saved restaurant.
4. **Data foundation** — dish templates, menu database, restaurant memory.
5. **AI used correctly** — AI parses and explains; it does *not* hallucinate calorie numbers.
6. **Scalability story** — cache menu scans, dish mappings, and recommendations.
7. **Cloud/SWE depth** — Next.js, FastAPI, Supabase, Cloud Run, LangChain, OCR, caching, storage.
8. **Monetization path** — free scans + paid unlimited scans / compare mode / saved restaurants / photo adjustment later.

---

## One-sentence pitches

**Product pitch:**

> MenuLens is a web app that helps fitness-conscious students and young adults decide
> where to eat and what to order at local restaurants without nutrition labels, using
> menu OCR, dish templates, calorie ranges, and goal-based recommendation.

**Technical pitch:**

> MenuLens uses a Next.js frontend, FastAPI backend, Supabase Postgres, OCR,
> LangChain-powered menu parsing, and a deterministic recommendation engine built on
> dish templates and calorie ranges to recommend restaurant orders based on user goals.
