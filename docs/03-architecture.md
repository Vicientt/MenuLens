# 03 — System Architecture

## High-level diagram

```text
┌──────────────┐      ┌─────────────────┐      ┌──────────────────┐
│  Next.js     │ ───► │   FastAPI       │ ───► │ Supabase Postgres│
│  (frontend)  │ ◄─── │   (backend)     │ ◄─── │  (database)      │
└──────────────┘      └────────┬────────┘      └──────────────────┘
                               │
                ┌──────────────┼───────────────┐
                ▼              ▼                ▼
         ┌────────────┐ ┌────────────┐  ┌──────────────┐
         │ OpenAI     │ │ LangChain  │  │ Supabase     │
         │ Vision API │ │ + OpenAI   │  │ Storage      │
         │ (menu      │ │ (parse,    │  │ (menu images)│
         │  parsing)  │ │  explain)  │  └──────────────┘
         └────────────┘ └────────────┘
```

**Core architectural principle:**

```text
Backend code:        calculates score, ranking, cache, database logic.
LLM / LangChain:     understands messy text and generates language.
```

The LLM is **never** the brain of recommendation. See
[`06-ai-and-langchain.md`](./06-ai-and-langchain.md).

---

## Frontend

```text
Next.js
TypeScript
Tailwind CSS
shadcn/ui
```

Purpose: responsive, mobile-friendly web app; camera/menu upload; saved restaurants
page; recommendation result UI.

## Backend

```text
FastAPI
Python
```

Purpose: restaurant lookup, menu upload, OpenAI vision parsing pipeline,
recommendation engine, cache
layer, API endpoints.

## Database

```text
Supabase Postgres
```

Stores: users, restaurants, menus, menu_items, dish_templates, saved_restaurants,
recommendation_cache, restaurant_memory. See
[`04-database-schema.md`](./04-database-schema.md).

## Auth

```text
Supabase Auth
```

Purpose: user accounts, saved restaurants, user goals/history.

## Storage

```text
Supabase Storage for MVP
Cloudflare R2 later
```

Purpose: menu images (and possibly dish photos later).

## AI Layer

```text
LangChain
OpenAI text + vision models
```

Purpose: structured menu image parsing, unknown dish classification, explanation
generation.

## Menu Image Parsing

```text
OpenAI vision model through LangChain
```

The MVP does not use Tesseract or Gemini. Uploaded menu images are sent to the
configured OpenAI vision model, which returns structured menu items plus raw visible
menu text.

## Cache

```text
MVP:    Postgres cache tables (recommendation_cache, menu_scan_cache)
Later:  Upstash Redis / Cloudflare KV
```

Purpose: avoid repeated image parsing, repeated LLM calls, and repeated recommendation
computations. See [`07-caching-and-optimization.md`](./07-caching-and-optimization.md).

## Hosting

```text
Frontend:            Cloudflare Pages
Backend:             Google Cloud Run
Database/Auth/Store: Supabase
```

Reasoning: avoids AWS, cheap/free for MVP, good SWE/cloud story.
