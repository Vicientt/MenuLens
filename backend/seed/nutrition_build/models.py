from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class TaxonomyEntry:
    dish_group: str
    meal_course: str
    query_aliases: list[str]


@dataclass
class NutritionRecord:
    source: str  # usda_fdc | menustat
    external_id: str
    food_name: str
    dish_group: str
    match_alias: str
    calories: float
    protein_g: float
    fat_g: float
    carbohydrate_g: float
    fiber_g: float | None = None
    sodium_mg: float | None = None
    serving_description: str | None = None
    source_dataset: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class GroupBuildResult:
    dish_group: str
    meal_course: str
    calorie_min: int
    calorie_max: int
    protein_score: int
    fullness_score: int
    oil_risk: int
    carb_risk: int
    confidence_default: str
    reason: str
    evidence_count: int = 0
    calorie_p25: int | None = None
    calorie_p50: int | None = None
    calorie_p90: int | None = None
    source_summary: dict[str, int] = field(default_factory=dict)
    quality_pass: bool = True

    def to_template_row(self) -> dict[str, Any]:
        return {
            "dish_group": self.dish_group,
            "meal_course": self.meal_course,
            "calorie_min": self.calorie_min,
            "calorie_max": self.calorie_max,
            "protein_score": self.protein_score,
            "fullness_score": self.fullness_score,
            "oil_risk": self.oil_risk,
            "carb_risk": self.carb_risk,
            "confidence_default": self.confidence_default,
            "reason": self.reason,
        }

    def to_manifest_row(self) -> dict[str, Any]:
        row = self.to_template_row()
        row.update(
            {
                "evidence_count": self.evidence_count,
                "calorie_p25": self.calorie_p25,
                "calorie_p50": self.calorie_p50,
                "calorie_p90": self.calorie_p90,
                "source_summary": self.source_summary,
                "quality_pass": self.quality_pass,
            }
        )
        return row
