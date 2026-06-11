# 10 — External Services & API Keys

## Required for MVP

### 1. Gemini API key

Used for:
- menu cleanup
- structured JSON parsing
- unknown dish classification
- explanation generation
- order script generation

### 2. Supabase URL + anon key + service role key

Used for:
- database
- auth
- storage

### 3. Google Cloud project credentials

Used for:
- Cloud Run deployment (backend)

---

## Optional but useful

### 4. USDA FoodData Central API key

Used later for:
- ingredient nutrition lookup
- building better template estimates

### 5. Open Food Facts

Usually open API access. Used for:
- packaged food / sauce / drink nutrition

### 6. Upstash Redis credentials

Used later for:
- production cache

### 7. Cloudflare account / API token

Used for:
- frontend deployment (Cloudflare Pages)
- optional Workers / KV / R2

---

## Suggested `.env` keys

```bash
# Gemini
GEMINI_API_KEY=

# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=

# Google Cloud (Cloud Run)
GOOGLE_APPLICATION_CREDENTIALS=

# Optional
USDA_FDC_API_KEY=
UPSTASH_REDIS_REST_URL=
UPSTASH_REDIS_REST_TOKEN=
CLOUDFLARE_API_TOKEN=
```

> Never commit real keys. Keep them in `.env` (git-ignored) and in the deployment
> platform's secret manager.
