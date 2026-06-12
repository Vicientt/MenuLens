"""MenuStat Excel loader for the one-time template build."""

from __future__ import annotations

import re
from pathlib import Path

from openpyxl import load_workbook

from seed.nutrition_build.models import NutritionRecord, TaxonomyEntry


def _norm_header(value: object) -> str:
    text = str(value or "").strip().lower()
    return re.sub(r"\s+", " ", text)


def _find_column(headers: list[str], *needles: str) -> int | None:
    for idx, header in enumerate(headers):
        for needle in needles:
            if needle in header:
                return idx
    return None


def _to_float(value: object) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _row_to_record(
    row: tuple,
    *,
    headers: list[str],
    name_idx: int,
    cal_idx: int,
    protein_idx: int | None,
    fat_idx: int | None,
    carb_idx: int | None,
    fiber_idx: int | None,
    sodium_idx: int | None,
    dish_group: str,
    match_alias: str,
    row_number: int,
) -> NutritionRecord | None:
    name = row[name_idx] if name_idx < len(row) else None
    if not name:
        return None
    calories = _to_float(row[cal_idx] if cal_idx < len(row) else None)
    if calories is None:
        return None
    protein = _to_float(row[protein_idx] if protein_idx is not None and protein_idx < len(row) else None)
    fat = _to_float(row[fat_idx] if fat_idx is not None and fat_idx < len(row) else None)
    carbs = _to_float(row[carb_idx] if carb_idx is not None and carb_idx < len(row) else None)
    if protein is None:
        protein = 0.0
    if fat is None:
        fat = 0.0
    if carbs is None:
        carbs = 0.0

    fiber = _to_float(row[fiber_idx] if fiber_idx is not None and fiber_idx < len(row) else None)
    sodium = _to_float(row[sodium_idx] if sodium_idx is not None and sodium_idx < len(row) else None)

    return NutritionRecord(
        source="menustat",
        external_id=f"menustat-row-{row_number}",
        food_name=str(name).strip(),
        dish_group=dish_group,
        match_alias=match_alias,
        calories=calories,
        protein_g=protein,
        fat_g=fat,
        carbohydrate_g=carbs,
        fiber_g=fiber,
        sodium_mg=sodium,
        serving_description="restaurant serving (MenuStat)",
        source_dataset="MenuStat",
    )


def load_menustat_rows(path: Path) -> tuple[list[str], list[tuple]]:
    if not path.exists():
        raise FileNotFoundError(f"MenuStat file not found: {path}")

    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    workbook.close()
    if not rows:
        return [], []

    headers = [_norm_header(cell) for cell in rows[0]]
    return headers, rows[1:]


def collect_for_entry(path: Path, entry: TaxonomyEntry) -> list[NutritionRecord]:
    headers, data_rows = load_menustat_rows(path)
    if not headers:
        return []

    name_idx = _find_column(headers, "food name", "item name", "menu item", "item")
    cal_idx = _find_column(headers, "calories", "energy")
    protein_idx = _find_column(headers, "protein")
    fat_idx = _find_column(headers, "total fat", " fat")
    carb_idx = _find_column(headers, "carbohydrate", "carbs", "total carbohydrate")
    fiber_idx = _find_column(headers, "fiber", "dietary fiber")
    sodium_idx = _find_column(headers, "sodium")

    if name_idx is None or cal_idx is None:
        raise ValueError(
            "Could not detect MenuStat columns. Expected food/item name and calories columns. "
            f"Headers found: {headers[:20]}"
        )

    aliases = [a.strip().lower() for a in entry.query_aliases if a.strip()]
    if not aliases:
        return []

    records: list[NutritionRecord] = []
    for row_number, row in enumerate(data_rows, start=2):
        name = row[name_idx] if name_idx < len(row) else None
        if not name:
            continue
        name_lower = str(name).lower()
        matched_alias = next((alias for alias in aliases if alias in name_lower), None)
        if not matched_alias:
            continue
        parsed = _row_to_record(
            row,
            headers=headers,
            name_idx=name_idx,
            cal_idx=cal_idx,
            protein_idx=protein_idx,
            fat_idx=fat_idx,
            carb_idx=carb_idx,
            fiber_idx=fiber_idx,
            sodium_idx=sodium_idx,
            dish_group=entry.dish_group,
            match_alias=matched_alias,
            row_number=row_number,
        )
        if parsed:
            records.append(parsed)
    return records
