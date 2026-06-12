"""USDA FoodData Central search client for the one-time template build."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import httpx

from seed.nutrition_build.models import NutritionRecord, TaxonomyEntry

USDA_SEARCH_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"

# Standard FDC nutrient IDs
NUTRIENT_ENERGY_KCAL = 1008
NUTRIENT_PROTEIN = 1003
NUTRIENT_FAT = 1004
NUTRIENT_CARB = 1005
NUTRIENT_FIBER = 1079
NUTRIENT_SODIUM = 1093

PREFERRED_DATA_TYPES = (
    "Survey (FNDDS)",
    "SR Legacy",
    "Foundation",
    "Branded",
)


def _nutrient_value(nutrients: list[dict], nutrient_id: int) -> float | None:
    for item in nutrients:
        if item.get("nutrientId") == nutrient_id or item.get("nutrientNumber") == str(
            nutrient_id
        ):
            value = item.get("value")
            if value is None:
                continue
            return float(value)
    return None


def _parse_food(
    food: dict,
    *,
    dish_group: str,
    match_alias: str,
) -> NutritionRecord | None:
    nutrients = food.get("foodNutrients") or []
    calories = _nutrient_value(nutrients, NUTRIENT_ENERGY_KCAL)
    protein = _nutrient_value(nutrients, NUTRIENT_PROTEIN)
    fat = _nutrient_value(nutrients, NUTRIENT_FAT)
    carbs = _nutrient_value(nutrients, NUTRIENT_CARB)
    if calories is None or protein is None or fat is None or carbs is None:
        return None

    fiber = _nutrient_value(nutrients, NUTRIENT_FIBER)
    sodium = _nutrient_value(nutrients, NUTRIENT_SODIUM)
    serving = food.get("servingSize")
    unit = food.get("servingSizeUnit") or ""
    serving_text = food.get("householdServingFullText")
    if serving_text:
        serving_desc = serving_text
    elif serving:
        serving_desc = f"{serving} {unit}".strip()
    else:
        serving_desc = "1 serving"

    return NutritionRecord(
        source="usda_fdc",
        external_id=str(food.get("fdcId", "")),
        food_name=str(food.get("description") or food.get("lowercaseDescription") or ""),
        dish_group=dish_group,
        match_alias=match_alias,
        calories=float(calories),
        protein_g=float(protein),
        fat_g=float(fat),
        carbohydrate_g=float(carbs),
        fiber_g=float(fiber) if fiber is not None else None,
        sodium_mg=float(sodium) if sodium is not None else None,
        serving_description=serving_desc,
        source_dataset=str(food.get("dataType") or "USDA FDC"),
    )


class UsdaClient:
    def __init__(
        self,
        api_key: str,
        *,
        cache_dir: Path | None = None,
        request_delay_s: float = 0.35,
    ) -> None:
        self.api_key = api_key
        self.cache_dir = cache_dir
        self.request_delay_s = request_delay_s
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _cache_path(self, query: str) -> Path | None:
        if not self.cache_dir:
            return None
        digest = hashlib.sha256(query.lower().encode()).hexdigest()[:16]
        return self.cache_dir / f"{digest}.json"

    def search_alias(self, alias: str, *, page_size: int = 25) -> list[dict]:
        query = alias.strip()
        cache_path = self._cache_path(query)
        if cache_path and cache_path.exists():
            return json.loads(cache_path.read_text(encoding="utf-8"))

        payload = {
            "query": query,
            "pageSize": page_size,
            "dataType": list(PREFERRED_DATA_TYPES),
        }
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                USDA_SEARCH_URL,
                params={"api_key": self.api_key},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        foods = data.get("foods") or []
        if cache_path:
            cache_path.write_text(json.dumps(foods, ensure_ascii=False), encoding="utf-8")
        time.sleep(self.request_delay_s)
        return foods

    def collect_for_entry(self, entry: TaxonomyEntry) -> list[NutritionRecord]:
        records: list[NutritionRecord] = []
        seen_ids: set[str] = set()
        for alias in entry.query_aliases:
            alias = alias.strip()
            if not alias:
                continue
            try:
                foods = self.search_alias(alias)
            except httpx.HTTPError as exc:
                print(f"  [USDA] alias={alias!r} failed: {exc}")
                continue
            for food in foods:
                fdc_id = str(food.get("fdcId", ""))
                if not fdc_id or fdc_id in seen_ids:
                    continue
                parsed = _parse_food(food, dish_group=entry.dish_group, match_alias=alias)
                if parsed is None:
                    continue
                seen_ids.add(fdc_id)
                records.append(parsed)
        return records
