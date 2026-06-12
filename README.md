# MenuLens

Eating-out decision engine — recommends what to order at local restaurants based on your goals.

## Project structure

```text
MenuLens/
├── backend/          FastAPI + LangChain + deterministic recommendation engine
├── frontend/         Next.js responsive web app
├── docs/             Full product & technical documentation
├── supabase/         SQL schema (run in Supabase SQL Editor)
└── .env.example      Environment variable template
```

## Prerequisites

- Python 3.11+
- Node.js 20+
- Supabase project (URL + service role key + anon key)
- OpenAI API key

## Setup

### 1. Supabase

1. Create a project at [supabase.com](https://supabase.com)
2. Run `supabase/schema.sql` in the SQL Editor
3. Create a Storage bucket named `menu-images`

### 2. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env   # fill in keys
PYTHONPATH=. python -m seed.build_dish_templates   # see seed/source_data/README.md
PYTHONPATH=. python -m seed.seed_data
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
cp ../.env.example .env.local   # fill NEXT_PUBLIC_* vars
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## API keys needed

| Key | Where to get it |
| --- | --- |
| `OPENAI_API_KEY` | [OpenAI Platform](https://platform.openai.com/api-keys) |
| `USDA_FDC_API_KEY` | [USDA FDC API Guide](https://fdc.nal.usda.gov/api-guide.html) (template build only) |
| `SUPABASE_URL` | Supabase → Project Settings → API |
| `SUPABASE_SERVICE_ROLE_KEY` | Same page (backend only) |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Same page (frontend) |

See `docs/10-external-services.md` for full details.

## Core rule

```text
Backend decides ranking and calorie ranges.
LLM only parses menus, classifies unknown dishes, and writes explanations.
```
