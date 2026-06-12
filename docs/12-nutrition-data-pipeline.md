# 12 — Nutrition Data Pipeline

## Goal

`dish_templates` should not be hand-written demo numbers. They should be generated
from traceable evidence records, with source names, source IDs, serving assumptions,
confidence, and a repeatable build process.

The app should still return **ranges**, not exact calories, because local restaurant
portion sizes and recipes vary.

---

## One-Time Build, No Cache

This pipeline is **not** part of the user recommendation flow.

For MVP, run it once:

```text
fetch source data once
→ clean/map data once
→ generate dish_templates.generated.json once
→ seed Supabase once
```

At runtime, MenuLens does **not** call USDA, MenuStat, Open Food Facts, Nutritionix, or
Edamam.

Runtime only uses:

```text
menu item
→ dish_name_mappings
→ dish_templates
→ score
→ recommendation
```

So there is no special cache layer for building `dish_templates`. The evidence tables
exist only to make the generated numbers auditable.

---

## What We Will Build

For the first real generated build, create **76 dish groups**:

```text
73 real food groups
3 fallback groups
```

The source of truth is:

```text
backend/seed/dish_taxonomy.json
```

That file is used by the one-time build pipeline. It contains:

```json
{
  "dish_group": "fried_noodle",
  "meal_course": "main",
  "query_aliases": ["pad thai", "pad see ew", "lo mein", "chow mein"]
}
```

Important:

```text
query_aliases are for building/searching only.
They do not go into dish_templates.
```

`dish_templates` is the small runtime table. `dish_taxonomy.json` is the build input.

### Dish Group Count

| Section | Count |
| --- | ---: |
| Soup / broth | 6 |
| Noodles / pasta | 7 |
| Rice / grain plates | 8 |
| Curry / stew | 5 |
| Protein mains | 9 |
| Sandwiches / handhelds | 9 |
| Salads / light items | 7 |
| Appetizers / sides | 8 |
| Desserts | 7 |
| Drinks | 7 |
| Fallback groups | 3 |
| **Total** | **76** |

Full list:

```text
clear_soup
cream_soup
broth_noodle_soup
rich_noodle_soup
stew_or_braised_soup
hot_pot_style
fried_noodle
sauced_noodle
cold_noodle
pasta_cream_sauce
pasta_tomato_sauce
pasta_oil_based
mac_and_cheese
fried_rice
rice_plate_grilled_protein
rice_plate_stir_fry
rice_plate_saucy
rice_bowl
grain_bowl
bibimbap_style
porridge_congee
coconut_curry_with_rice
cream_curry_with_rice
tomato_curry_with_rice
dry_curry_or_masala
stew_with_starch
grilled_protein_plate
roasted_protein_plate
stir_fried_protein
deep_fried_protein
breaded_cutlet
bbq_meat_plate
seafood_grilled
seafood_fried
tofu_or_plant_protein
sandwich_lean
sandwich_saucy
wrap
burrito
taco
burger
fried_chicken_sandwich
gyro_shawarma
banh_mi
green_salad_light
salad_with_protein
salad_creamy_dressing
slaw
vegetable_side
seaweed_salad
fresh_roll_or_summer_roll
fried_appetizer
dumpling_steamed
dumpling_fried
fries_or_potato_side
rice_side
noodle_side
bread_side
sauce_or_dip
cake_pastry
ice_cream
fried_dessert
sweet_rice_dessert
custard_pudding
cookie_brownie
fruit_dessert
zero_calorie_drink
sweetened_drink
milk_tea_boba
smoothie
coffee_milk_sugar
alcohol_cocktail
beer_wine
unknown_light
unknown_mixed_entree
unknown_high_risk
```

---

## How The Pipeline Runs

This is the intended command:

```bash
cd backend
source .venv/bin/activate
PYTHONPATH=. python -m seed.build_dish_templates \
  --taxonomy seed/dish_taxonomy.json \
  --menustat-file seed/source_data/menustat_2022.xlsx \
  --out seed/dish_templates.generated.json
```

The script does this:

```text
1. Read backend/seed/dish_taxonomy.json
2. For each dish_group, take query_aliases
3. Fetch USDA FoodData Central records for those aliases
4. Read MenuStat Excel rows
5. Normalize all records to calories/protein/fat/carbs/fiber/sodium per serving
6. Attach records to the matching dish_group
7. Remove bad rows and extreme outliers
8. Compute percentile stats per dish_group
9. Convert percentile stats to scoring fields
10. Write backend/seed/dish_templates.generated.json
11. Run seed script to upsert generated templates into Supabase
```

Then seed:

```bash
cd backend
PYTHONPATH=. python -m seed.seed_data
```

Runtime app never runs this pipeline.

---

## API Keys And Files

For MVP, only one new key is needed:

```text
USDA_FDC_API_KEY
```

Put it in:

```text
backend/.env
```

Also document it in:

```text
.env.example
```

How to get it:

1. Go to the USDA FoodData Central API Guide:
   https://fdc.nal.usda.gov/api-guide.html
2. Click **Get an API Key** / **Sign up to obtain a key**.
3. Use the data.gov signup form.
4. Copy the generated key.
5. Paste it into `backend/.env`:

```bash
USDA_FDC_API_KEY=your_key_here
```

MenuStat needs no key:

1. Go to https://www.menustat.org/data.html
2. Download an annual Excel file, for example 2022.
3. Put it here:

```text
backend/seed/source_data/menustat_2022.xlsx
```

Open Food Facts needs no key for read API, but for MVP we do not need it unless we want
better drink/snack/sauce data.

Do not use Nutritionix or Edamam for MVP unless we decide to pay/use commercial APIs.

---

## Output Shape

The generated file should be:

```text
backend/seed/dish_templates.generated.json
```

Each row looks like:

```json
{
  "dish_group": "fried_noodle",
  "meal_course": "main",
  "calorie_min": 780,
  "calorie_max": 1320,
  "protein_score": 3,
  "fullness_score": 4,
  "oil_risk": 5,
  "carb_risk": 5,
  "confidence_default": "medium",
  "reason": "Generated from USDA FoodData Central and MenuStat evidence; high carb and oil risk from restaurant-style stir-fried noodle records."
}
```

This output is decided by:

```text
dish_taxonomy.json
source nutrition records
data cleaning rules
percentile rules
scoring derivation rules
quality gates
```

`calorie_min` and `calorie_max`:

```text
calorie_min = p25 calories from accepted evidence rows
calorie_max = p90 calories from accepted evidence rows
```

Scores:

```text
protein_score = based on median protein_g and protein calorie ratio
fullness_score = based on protein_g + fiber_g + dish structure
oil_risk = based on median fat_g + cooking method
carb_risk = based on median carbohydrate_g + starch/noodle/rice base
```

Confidence:

```text
high   = enough evidence, good source mix, low variance
medium = enough evidence, but restaurant variance is meaningful
low    = weak evidence, missing serving sizes, or fallback group
```

Quality gate:

```text
Do not publish a dish_group if evidence_count is too low or source rows are messy.
Fallback to unknown_mixed_entree / unknown_high_risk instead.
```

---

## Short Method

The method is:

```text
dish group taxonomy
→ query reliable nutrition sources
→ store raw nutrition evidence
→ map evidence rows to dish groups
→ compute calorie/nutrient percentiles
→ generate dish_templates
→ use dish_templates at recommendation time
```

In plain language:

1. Define many dish groups, e.g. `ice_cream`, `cake_pastry`, `fried_noodle`,
   `broth_noodle_soup`, `cream_curry`.
2. For each group, define search aliases, e.g. `fried_noodle = pad thai, lo mein,
   chow mein`.
3. Fetch nutrition records from USDA, MenuStat, and optional sources.
4. Normalize every record into the same shape: calories, protein, fat, carbs, fiber,
   sodium, serving size.
5. Attach each record to a dish group.
6. Attach each dish group to a high-level meal course: `main`, `drink`, `dessert`,
   `appetizer`, or `other`.
7. For each dish group, compute percentiles:

```text
calorie_min = p25
calorie_max = p90
```

8. Generate `dish_templates.generated.json`.
9. Seed Supabase from that generated file.

The recommendation system still reads from `dish_templates`, but the numbers now come
from evidence instead of guesses.

---

## Data Fetching / API Keys

| Source | Need API key? | How to fetch | How to get access |
| --- | --- | --- | --- |
| USDA FoodData Central | Yes | REST API or bulk downloads | Sign up from the USDA API Guide / data.gov key link: https://fdc.nal.usda.gov/api-guide.html |
| MenuStat | No | Download annual Excel files from the website; CSVs are also on Harvard Dataverse | https://www.menustat.org/data.html |
| FDA Menu Labeling | No central API | Use as policy/source context; optionally import official chain nutrition PDFs manually | https://www.fda.gov/food/nutrition-food-labeling-and-critical-foods/menu-labeling-requirements |
| Open Food Facts | No key for read APIs | API read calls or bulk export; must use a real User-Agent | https://openfoodfacts.github.io/openfoodfacts-server/api/ |
| Nutritionix | Yes | REST API with `x-app-id` and `x-app-key` | Create an account/app from Nutritionix/Syndigo docs |
| Edamam | Yes | REST API with `app_id` and `app_key` | Create an app from Edamam developer portal |

For MVP, use:

```text
USDA FoodData Central + MenuStat
```

Then add Open Food Facts for drinks/snacks/sauces. Add Nutritionix/Edamam only if we
need paid/commercial enrichment.

---

## Expanded Dish Groups

The current groups are too broad. For example, `dessert` is too vague because cake,
ice cream, fried banana, and mango sticky rice behave differently.

Use a more detailed taxonomy with fallback groups.

### Soup / Broth

```text
clear_soup
cream_soup
broth_noodle_soup
rich_noodle_soup
stew_or_braised_soup
hot_pot_style
```

Examples:

```text
Tom Yum → clear_soup
Pho → broth_noodle_soup
Ramen → rich_noodle_soup
Clam chowder → cream_soup
```

### Noodles / Pasta

```text
fried_noodle
sauced_noodle
cold_noodle
pasta_cream_sauce
pasta_tomato_sauce
pasta_oil_based
mac_and_cheese
```

Examples:

```text
Pad Thai → fried_noodle
Lo Mein → fried_noodle
Spaghetti marinara → pasta_tomato_sauce
Fettuccine Alfredo → pasta_cream_sauce
```

### Rice / Grain Plates

```text
fried_rice
rice_plate_grilled_protein
rice_plate_stir_fry
rice_plate_saucy
rice_bowl
grain_bowl
bibimbap_style
porridge_congee
```

Examples:

```text
Com Tam → rice_plate_grilled_protein
Basil Chicken Rice → rice_plate_stir_fry
Teriyaki Chicken Bowl → rice_bowl
Kimchi Fried Rice → fried_rice
```

### Curry / Stew

```text
coconut_curry_with_rice
cream_curry_with_rice
tomato_curry_with_rice
dry_curry_or_masala
stew_with_starch
```

Examples:

```text
Thai Green Curry → coconut_curry_with_rice
Butter Chicken → cream_curry_with_rice
Chana Masala → dry_curry_or_masala
```

### Protein Mains

```text
grilled_protein_plate
roasted_protein_plate
stir_fried_protein
deep_fried_protein
breaded_cutlet
bbq_meat_plate
seafood_grilled
seafood_fried
tofu_or_plant_protein
```

Examples:

```text
Chicken Satay → grilled_protein_plate
Katsu → breaded_cutlet
Orange Chicken → deep_fried_protein
Grilled Salmon → seafood_grilled
```

### Sandwiches / Handhelds

```text
sandwich_lean
sandwich_saucy
wrap
burrito
taco
burger
fried_chicken_sandwich
gyro_shawarma
banh_mi
```

### Salads / Light Items

```text
green_salad_light
salad_with_protein
salad_creamy_dressing
slaw
vegetable_side
seaweed_salad
fresh_roll_or_summer_roll
```

### Appetizers / Sides

```text
fried_appetizer
dumpling_steamed
dumpling_fried
fries_or_potato_side
rice_side
noodle_side
bread_side
sauce_or_dip
```

### Desserts

```text
cake_pastry
ice_cream
fried_dessert
sweet_rice_dessert
custard_pudding
cookie_brownie
fruit_dessert
```

Examples:

```text
Cheesecake → cake_pastry
Ice Cream → ice_cream
Mango Sticky Rice → sweet_rice_dessert
Fried Banana → fried_dessert
```

### Drinks

```text
zero_calorie_drink
sweetened_drink
milk_tea_boba
smoothie
coffee_milk_sugar
alcohol_cocktail
beer_wine
```

### Fallback Groups

Fallback groups are important when classification is uncertain:

```text
unknown_light
unknown_mixed_entree
unknown_high_risk
```

Rule:

```text
If confidence is low, choose a conservative wider calorie range.
```

---

## Main Bottlenecks and Fixes

| Bottleneck | Why it happens | Fix |
| --- | --- | --- |
| Dish group too broad | `dessert` can mean cake, ice cream, fried banana, sweet rice | Use expanded taxonomy plus fallback groups |
| Wrong source match | Search term `curry` may return curry sauce, curry chicken, curry rice, frozen meals | Store evidence rows first, then require group confidence and review low-confidence rows |
| Portion size mismatch | USDA may be per 100g or generic serving, local restaurants serve bigger portions | Use MenuStat to calibrate restaurant portions; use p25-p90 ranges instead of exact values |
| API rate limits | USDA/Open Food Facts/commercial APIs have request limits | For MVP, fetch once; prefer MenuStat/USDA bulk downloads when possible |
| Bad/incomplete nutrition rows | Some records miss serving weight or nutrients | Add quality gates and exclude weak rows from generated templates |
| Local restaurant variation | One restaurant may use more oil/rice than another | Later use `restaurant_memory` and community feedback modifiers |
| Too many dish groups | More groups can improve precision but make classification harder | Use parent/child taxonomy: detailed group first, fallback to parent group if confidence is low |

---

## Recommended Source Priority

### Tier 1 — USDA FoodData Central

Use this as the primary baseline for generic foods and prepared-food references.

Useful FDC data types:

- **FNDDS / Survey Foods**: foods reported in What We Eat in America / NHANES; useful
  for common prepared dishes and eating occasions.
- **Foundation Foods**: strong analytical metadata for raw/minimally processed foods.
- **SR Legacy**: historical generic food data.
- **Branded Foods**: packaged/brand label data; useful for drinks, sauces, sides, and
  packaged items, less useful for local restaurant dishes.

Why:

- Government source.
- API and bulk downloads exist.
- Public-domain / CC0 data.
- Good nutrient structure: calories, protein, fat, carbs, fiber, sodium, serving weight
  where available.

### Tier 2 — MenuStat

Use this to calibrate **restaurant-style portions**.

Why:

- Free restaurant nutrition dataset.
- Built specifically from large chain restaurant menu nutrition.
- Useful for distributions like: fried noodle, fried rice, bowls, sandwiches, drinks,
  desserts, sides.

Limitations:

- Chain restaurants are not identical to local restaurants.
- Data is a snapshot of posted restaurant nutrition at collection time.
- Some years/items may have incomplete nutrients.

### Tier 3 — FDA Menu Labeling / Official Restaurant Nutrition PDFs

Use FDA rules as the reason this data is available, then optionally collect nutrition
PDFs from large chains.

Why:

- Covered chains with 20+ locations must disclose calories and written nutrition for
  standard menu items.
- Official restaurant nutrition PDFs can serve as high-confidence anchor examples.

Limitations:

- No central FDA API of all restaurant menu items.
- Requires per-restaurant scraping/import and careful terms review.

### Tier 4 — Open Food Facts

Use mostly for packaged products, drinks, snacks, sauces, and branded grocery items.

Why:

- Open data and API.
- Good for barcode/product-style data.

Limitations:

- Volunteer-submitted data, so it should not be treated as authoritative.
- Not a strong source for local restaurant cooked dishes.

### Tier 5 — Commercial APIs

Nutritionix and Edamam can be useful later.

Nutritionix:

- Natural-language nutrient API.
- Useful for parsing text like "2 cups fried rice" or "1 chicken burrito".
- Requires authentication.

Edamam:

- Recipe/ingredient nutrition analysis.
- Useful for decomposing recipes and estimating cooking effects.
- Commercial licensing needs review before production use.

---

## Proposed Tables

Keep `dish_templates` as the runtime table, but generate it from evidence tables.

### `nutrition_sources`

Tracks where evidence came from.

```sql
create table nutrition_sources (
  id uuid primary key default uuid_generate_v4(),
  name text not null,
  source_type text not null, -- usda_fdc, menustat, restaurant_pdf, open_food_facts, commercial_api
  base_url text,
  license text,
  reliability_tier int not null check (reliability_tier between 1 and 5),
  notes text,
  created_at timestamptz not null default now()
);
```

### `nutrition_food_records`

Stores normalized nutrition records from external sources.

```sql
create table nutrition_food_records (
  id uuid primary key default uuid_generate_v4(),
  source_id uuid not null references nutrition_sources(id),
  external_id text,
  source_dataset text, -- e.g. FNDDS 2021-2023, MenuStat 2022
  food_name text not null,
  brand_or_restaurant text,
  category text,
  serving_description text,
  serving_weight_g numeric,
  calories numeric,
  protein_g numeric,
  fat_g numeric,
  saturated_fat_g numeric,
  carbohydrate_g numeric,
  fiber_g numeric,
  sugar_g numeric,
  sodium_mg numeric,
  source_record jsonb,
  citation_url text,
  imported_at timestamptz not null default now(),
  unique (source_id, external_id)
);
```

### `dish_group_evidence`

Maps source records into MenuLens dish groups.

```sql
create table dish_group_evidence (
  id uuid primary key default uuid_generate_v4(),
  nutrition_food_record_id uuid not null references nutrition_food_records(id),
  dish_group text not null,
  match_method text not null, -- rule, embedding, llm_reviewed, human_reviewed
  match_confidence text not null default 'medium',
  included_in_template boolean not null default true,
  exclusion_reason text,
  created_at timestamptz not null default now()
);
```

### `dish_template_versions`

Version each generated template build.

```sql
create table dish_template_versions (
  id uuid primary key default uuid_generate_v4(),
  version_label text not null unique,
  build_notes text,
  source_snapshot jsonb not null,
  created_at timestamptz not null default now()
);
```

### Updated `dish_templates`

Add provenance fields to the current runtime table.

```sql
alter table dish_templates
  add column if not exists template_version_id uuid references dish_template_versions(id),
  add column if not exists evidence_count int,
  add column if not exists calorie_p25 int,
  add column if not exists calorie_p50 int,
  add column if not exists calorie_p75 int,
  add column if not exists calorie_p90 int,
  add column if not exists source_summary jsonb,
  add column if not exists generated_at timestamptz;
```

---

## Build Pipeline

### Step 1 — Define dish groups

Keep the current groups, but make them explicit and stable:

```text
soup
noodle_soup
fried_noodle
fried_rice
rice_plate
curry_with_rice
bowl
salad_or_light_side
fried_appetizer
sandwich_or_wrap
grilled_plate
deep_fried_main
dessert
drink
side_starch
```

Each group can have query terms in the one-time build config, but those aliases do not
need to be stored in the runtime `dish_templates` table:

```json
{
  "fried_noodle": ["pad thai", "lo mein", "chow mein", "stir fry noodles"],
  "noodle_soup": ["pho", "ramen", "udon soup", "noodle soup"],
  "fried_rice": ["fried rice", "kimchi fried rice", "thai fried rice"]
}
```

### Step 2 — Extract source records

Use import jobs:

```text
import_usda_fdc.py
import_menustat.py
import_open_food_facts.py
import_restaurant_pdf_manual.py
```

For USDA, prefer:

```text
POST /fdc/v1/foods/search
GET  /fdc/v1/food/{fdcId}
```

For MenuStat, download annual Excel/CSV files and normalize them into
`nutrition_food_records`.

### Step 3 — Normalize units

Normalize to:

```text
calories per serving
protein_g per serving
fat_g per serving
carbohydrate_g per serving
fiber_g per serving
sodium_mg per serving
serving_weight_g if available
```

If the source only provides per-100g values and no serving size, keep the record but
mark it lower confidence for restaurant portion estimation.

### Step 4 — Map records to dish groups

Use a layered matcher:

1. Exact curated aliases.
2. Keyword/rule matcher.
3. Embedding similarity.
4. LLM suggestion.
5. Human review for low-confidence records.

The LLM may suggest a group, but it should not silently approve evidence. Low-confidence
items should be queued for review.

### Step 5 — Build robust template statistics

For each `dish_group`, compute:

```text
evidence_count
calorie_p10
calorie_p25
calorie_p50
calorie_p75
calorie_p90
protein median
fat median
carb median
fiber median
sodium median
source mix
```

Use percentiles instead of raw min/max. Raw min/max can be distorted by kids meals,
sides, combo meals, and bad source rows.

Suggested runtime range:

```text
calorie_min = p25
calorie_max = p90
```

For groups with weak evidence, widen the range and set `confidence_default = low`.

### Step 6 — Derive scoring fields

Generate the current scoring fields from nutrient distributions:

```text
protein_score:
  based on protein_g and protein calories / total calories

fullness_score:
  based on protein_g + fiber_g + dish structure tag

oil_risk:
  based on fat_g, fat calories / total calories, and cooking method keywords

carb_risk:
  based on carbohydrate_g, carb calories / total calories, and starch-base keywords
```

Example rule:

```text
oil_risk = 5 if median fat_g >= 35 or group contains "fried"
oil_risk = 1 if broth/soup group and median fat_g < 10
```

### Step 7 — Quality gates

Do not publish a generated template unless it passes:

```text
minimum evidence_count, e.g. >= 8
at least one Tier 1 or Tier 2 source
calorie_p90 > calorie_p25
calorie_p50 within plausible restaurant serving range
no obvious unit errors, e.g. 30,000 calories
human approval for new dish groups
```

### Step 8 — Publish

Generated templates become seed data:

```text
backend/seed/dish_templates.generated.json
```

Then the seed script upserts the generated templates into `dish_templates`.

Keep the current manual JSON as:

```text
backend/seed/dish_templates.demo.json
```

---

## Example: `fried_noodle`

Evidence records might include:

```text
USDA/FNDDS: noodle stir-fry style items
MenuStat: chain restaurant lo mein / chow mein / pad thai-like entrees
Official restaurant PDFs: large chain noodle entrees
```

Generated template:

```json
{
  "dish_group": "fried_noodle",
  "calorie_min": 780,
  "calorie_max": 1320,
  "calorie_p25": 780,
  "calorie_p50": 980,
  "calorie_p75": 1180,
  "calorie_p90": 1320,
  "protein_score": 3,
  "fullness_score": 4,
  "oil_risk": 5,
  "carb_risk": 5,
  "confidence_default": "medium",
  "evidence_count": 42,
  "source_summary": {
    "usda_fdc": 12,
    "menustat": 24,
    "restaurant_pdf": 6
  },
  "reason": "Generated from restaurant and USDA prepared-food records; high median carbs and fat from stir-fried noodles, oil, sauce, and large portions."
}
```

---

## Recommendation

Build this in two phases:

1. **MVP legitimacy pass**
   - Add provenance columns.
   - Import USDA FDC and MenuStat.
   - Generate calorie percentiles for the current 15 groups.

2. **Production data moat**
   - Add human review UI.
   - Add official restaurant PDF import.
   - Add community feedback and `restaurant_memory` modifiers.

---

## References

- USDA FoodData Central API Guide: https://fdc.nal.usda.gov/api-guide.html
- USDA FoodData Central data overview: https://fdc.nal.usda.gov/
- MenuStat restaurant nutrition datasets: https://www.menustat.org/data.html
- MenuStat FAQ / methods notes: https://www.menustat.org/faq.html
- FDA menu labeling requirements: https://www.fda.gov/food/nutrition-food-labeling-and-critical-foods/menu-labeling-requirements
- Open Food Facts API documentation: https://openfoodfacts.github.io/openfoodfacts-server/api/
- Nutritionix natural language nutrients API: https://docx.syndigo.com/developers/docs/natural-language-for-nutrients
- Edamam Nutrition Analysis API: https://developer.edamam.com/edamam-docs-nutrition-api
