# Nutrition source files (not committed — download manually)

Place downloaded files here before running the template build pipeline.

## 1. USDA FoodData Central API key (required unless `--skip-usda`)

| Step | Action |
| --- | --- |
| Site | https://fdc.nal.usda.gov/api-guide.html |
| Sign up | Click **Get an API Key** → data.gov signup form |
| Save key | Add to `backend/.env`: `USDA_FDC_API_KEY=your_key_here` |

Also documented in repo root `.env.example`.

The build script calls `POST https://api.nal.usda.gov/fdc/v1/foods/search` once per
`query_alias` (~268 calls). By default it **does not cache** responses — one run, one
fetch. A short delay between calls avoids rate limits.

Optional: pass `--cache-usda` only if you need to **re-run** the build during development
(caches under `seed/build_output/usda_cache/`).

## 2. MenuStat Excel file (required unless `--skip-menustat`)

| Step | Action |
| --- | --- |
| Site | https://www.menustat.org/data.html |
| Download | Latest annual Excel file (e.g. **MenuStat 2022**) |
| Save as | `backend/seed/source_data/menustat_2022.xlsx` |

Alternative CSV from Harvard Dataverse is fine — convert/rename to `.xlsx` or adjust
`--menustat-file` when running the build.

Expected columns (case-insensitive):

- Food / item name
- Calories
- Protein, Total Fat, Carbohydrates (optional but recommended)
- Fiber, Sodium (optional)

## 3. Open Food Facts (optional — not used in MVP build)

| Site | https://world.openfoodfacts.org/ |
| API docs | https://openfoodfacts.github.io/openfoodfacts-server/api/ |
| Key | Not required for read API |

Not wired into the current build script. Add later for drinks/snacks/sauces.

## Run the build

```bash
cd backend
source .venv/bin/activate
pip install -r requirements.txt

# Full build (USDA + MenuStat)
PYTHONPATH=. python -m seed.build_dish_templates

# USDA only
PYTHONPATH=. python -m seed.build_dish_templates --skip-menustat

# MenuStat only
PYTHONPATH=. python -m seed.build_dish_templates --skip-usda
```

## Outputs

| File | Purpose |
| --- | --- |
| `seed/dish_templates.generated.json` | Runtime seed for Supabase `dish_templates` |
| `seed/dish_name_mappings.generated.json` | Alias mappings from taxonomy |
| `seed/build_output/nutrition_evidence.json` | Auditable raw evidence rows |
| `seed/build_output/build_manifest.json` | Per-group stats, quality gates, source counts |
| `seed/build_output/usda_cache/` | Optional — only if you used `--cache-usda` |

Then seed Supabase:

```bash
PYTHONPATH=. python -m seed.seed_data
```
