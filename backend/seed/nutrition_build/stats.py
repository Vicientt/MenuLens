import statistics
from collections import Counter

from seed.nutrition_build.models import GroupBuildResult, NutritionRecord, TaxonomyEntry

MIN_EVIDENCE = 8
MIN_CALORIES = 20
MAX_CALORIES = 3500

FALLBACK_TEMPLATES: dict[str, dict[str, int | str]] = {
    "unknown_light": {
        "calorie_min": 80,
        "calorie_max": 350,
        "protein_score": 2,
        "fullness_score": 2,
        "oil_risk": 1,
        "carb_risk": 2,
        "confidence_default": "low",
    },
    "unknown_mixed_entree": {
        "calorie_min": 450,
        "calorie_max": 1100,
        "protein_score": 3,
        "fullness_score": 3,
        "oil_risk": 3,
        "carb_risk": 3,
        "confidence_default": "low",
    },
    "unknown_high_risk": {
        "calorie_min": 750,
        "calorie_max": 1500,
        "protein_score": 2,
        "fullness_score": 3,
        "oil_risk": 5,
        "carb_risk": 5,
        "confidence_default": "low",
    },
}


def percentile(values: list[float], p: float) -> float:
    if not values:
        raise ValueError("percentile() requires at least one value")
    if len(values) == 1:
        return values[0]
    ordered = sorted(values)
    k = (len(ordered) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(ordered) - 1)
    if f == c:
        return ordered[f]
    return ordered[f] + (ordered[c] - ordered[f]) * (k - f)


def _clamp_score(value: float) -> int:
    return max(1, min(5, round(value)))


def _derive_protein_score(median_protein_g: float, median_calories: float) -> int:
    if median_calories <= 0:
        return 2
    ratio = (median_protein_g * 4) / median_calories
    if ratio >= 0.28:
        return 5
    if ratio >= 0.22:
        return 4
    if ratio >= 0.15:
        return 3
    if ratio >= 0.08:
        return 2
    return 1


def _derive_fullness_score(
    median_protein_g: float, median_fiber_g: float, dish_group: str
) -> int:
    base = 2.0
    base += min(median_protein_g / 15.0, 1.5)
    base += min((median_fiber_g or 0) / 4.0, 1.0)
    if any(token in dish_group for token in ("soup", "salad", "broth", "stew")):
        base += 0.8
    if "bowl" in dish_group or "plate" in dish_group:
        base += 0.4
    return _clamp_score(base)


def _derive_oil_risk(median_fat_g: float, median_calories: float, dish_group: str) -> int:
    fat_ratio = (median_fat_g * 9) / median_calories if median_calories > 0 else 0.3
    base = 1.0 + fat_ratio * 8
    if any(token in dish_group for token in ("fried", "deep_fried", "crispy")):
        base = max(base, 4.5)
    if "cream" in dish_group or "butter" in dish_group:
        base = max(base, 3.5)
    if any(token in dish_group for token in ("clear_soup", "broth", "zero_calorie")):
        base = min(base, 2.0)
    return _clamp_score(base)


def _derive_carb_risk(
    median_carb_g: float, median_calories: float, dish_group: str
) -> int:
    carb_ratio = (median_carb_g * 4) / median_calories if median_calories > 0 else 0.4
    base = 1.0 + carb_ratio * 6
    if any(
        token in dish_group
        for token in ("rice", "noodle", "pasta", "bread", "burger", "burrito", "taco")
    ):
        base = max(base, 3.5)
    if "drink" in dish_group or dish_group.endswith("_drink"):
        base = max(base, 3.0)
    if dish_group in ("zero_calorie_drink", "clear_soup", "green_salad_light"):
        base = min(base, 2.0)
    return _clamp_score(base)


def _confidence(
    evidence_count: int,
    source_summary: dict[str, int],
    calorie_p25: float,
    calorie_p90: float,
    *,
    is_fallback_group: bool,
) -> str:
    if is_fallback_group:
        return "low"
    tier12 = source_summary.get("usda_fdc", 0) + source_summary.get("menustat", 0)
    spread = calorie_p90 - calorie_p25
    if evidence_count >= MIN_EVIDENCE and tier12 >= 3 and spread <= 900:
        return "high"
    if evidence_count >= MIN_EVIDENCE and tier12 >= 1:
        return "medium"
    if evidence_count >= 3:
        return "low"
    return "low"


def _filter_records(records: list[NutritionRecord]) -> list[NutritionRecord]:
    cleaned: list[NutritionRecord] = []
    for row in records:
        if row.calories < MIN_CALORIES or row.calories > MAX_CALORIES:
            continue
        if row.protein_g < 0 or row.fat_g < 0 or row.carbohydrate_g < 0:
            continue
        cleaned.append(row)
    return cleaned


def _reason_text(
    entry: TaxonomyEntry,
    evidence_count: int,
    source_summary: dict[str, int],
    *,
    quality_pass: bool,
) -> str:
    parts = []
    if source_summary.get("usda_fdc"):
        parts.append(f"USDA FDC n={source_summary['usda_fdc']}")
    if source_summary.get("menustat"):
        parts.append(f"MenuStat n={source_summary['menustat']}")
    source_text = ", ".join(parts) if parts else "fallback defaults"
    if quality_pass:
        return (
            f"Generated from {source_text}; calorie range uses p25–p90 "
            f"over {evidence_count} accepted evidence rows for {entry.dish_group}."
        )
    return (
        f"Insufficient evidence (n={evidence_count}, need >={MIN_EVIDENCE}); "
        f"used widened fallback range. Sources tried: {source_text}."
    )


def build_group_result(
    entry: TaxonomyEntry,
    records: list[NutritionRecord],
) -> GroupBuildResult:
    is_fallback_group = entry.dish_group in FALLBACK_TEMPLATES
    cleaned = _filter_records(records)
    source_summary = dict(Counter(row.source for row in cleaned))

    if is_fallback_group:
        fb = FALLBACK_TEMPLATES[entry.dish_group]
        return GroupBuildResult(
            dish_group=entry.dish_group,
            meal_course=entry.meal_course,
            calorie_min=int(fb["calorie_min"]),
            calorie_max=int(fb["calorie_max"]),
            protein_score=int(fb["protein_score"]),
            fullness_score=int(fb["fullness_score"]),
            oil_risk=int(fb["oil_risk"]),
            carb_risk=int(fb["carb_risk"]),
            confidence_default=str(fb["confidence_default"]),
            reason=(
                "Fallback dish group template (no alias search). "
                "Used when classification confidence is low."
            ),
            evidence_count=0,
            source_summary=source_summary,
            quality_pass=True,
        )

    if not cleaned:
        fb = FALLBACK_TEMPLATES["unknown_mixed_entree"]
        return GroupBuildResult(
            dish_group=entry.dish_group,
            meal_course=entry.meal_course,
            calorie_min=int(fb["calorie_min"]),
            calorie_max=int(fb["calorie_max"]),
            protein_score=int(fb["protein_score"]),
            fullness_score=int(fb["fullness_score"]),
            oil_risk=int(fb["oil_risk"]),
            carb_risk=int(fb["carb_risk"]),
            confidence_default="low",
            reason=(
                f"No accepted evidence rows for {entry.dish_group}. "
                "Run build with USDA + MenuStat sources configured."
            ),
            evidence_count=0,
            source_summary=source_summary,
            quality_pass=False,
        )

    calories = [row.calories for row in cleaned]
    proteins = [row.protein_g for row in cleaned]
    fats = [row.fat_g for row in cleaned]
    carbs = [row.carbohydrate_g for row in cleaned]
    fibers = [row.fiber_g or 0.0 for row in cleaned]

    p25 = percentile(calories, 25)
    p50 = percentile(calories, 50)
    p90 = percentile(calories, 90)
    quality_pass = (
        len(cleaned) >= MIN_EVIDENCE
        and p90 > p25
        and (source_summary.get("usda_fdc", 0) + source_summary.get("menustat", 0)) >= 1
    )

    if not quality_pass:
        fb = FALLBACK_TEMPLATES["unknown_mixed_entree"]
        widen_min = int(min(p25, fb["calorie_min"]))
        widen_max = int(max(p90, fb["calorie_max"]))
        if widen_max <= widen_min:
            widen_max = widen_min + 200
        return GroupBuildResult(
            dish_group=entry.dish_group,
            meal_course=entry.meal_course,
            calorie_min=widen_min,
            calorie_max=widen_max,
            protein_score=_derive_protein_score(
                statistics.median(proteins), statistics.median(calories)
            ),
            fullness_score=_derive_fullness_score(
                statistics.median(proteins),
                statistics.median(fibers),
                entry.dish_group,
            ),
            oil_risk=_derive_oil_risk(
                statistics.median(fats), statistics.median(calories), entry.dish_group
            ),
            carb_risk=_derive_carb_risk(
                statistics.median(carbs), statistics.median(calories), entry.dish_group
            ),
            confidence_default="low",
            reason=_reason_text(
                entry, len(cleaned), source_summary, quality_pass=False
            ),
            evidence_count=len(cleaned),
            calorie_p25=int(p25),
            calorie_p50=int(p50),
            calorie_p90=int(p90),
            source_summary=source_summary,
            quality_pass=False,
        )

    return GroupBuildResult(
        dish_group=entry.dish_group,
        meal_course=entry.meal_course,
        calorie_min=int(p25),
        calorie_max=int(p90),
        protein_score=_derive_protein_score(statistics.median(proteins), p50),
        fullness_score=_derive_fullness_score(
            statistics.median(proteins), statistics.median(fibers), entry.dish_group
        ),
        oil_risk=_derive_oil_risk(statistics.median(fats), p50, entry.dish_group),
        carb_risk=_derive_carb_risk(statistics.median(carbs), p50, entry.dish_group),
        confidence_default=_confidence(
            len(cleaned), source_summary, p25, p90, is_fallback_group=False
        ),
        reason=_reason_text(entry, len(cleaned), source_summary, quality_pass=True),
        evidence_count=len(cleaned),
        calorie_p25=int(p25),
        calorie_p50=int(p50),
        calorie_p90=int(p90),
        source_summary=source_summary,
        quality_pass=True,
    )
