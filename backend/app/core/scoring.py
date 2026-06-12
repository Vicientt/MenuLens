"""Deterministic recommendation scoring — LLM must never decide ranking."""

from app.core.constants import GoalType


def _calorie_mid(calorie_min: int, calorie_max: int) -> float:
    return (calorie_min + calorie_max) / 2


def _calorie_risk(calorie_min: int, calorie_max: int, calories_left: int | None) -> float:
    mid = _calorie_mid(calorie_min, calorie_max)
    if calories_left is None:
        return mid / 1000
    if mid > calories_left:
        return 5.0
    return (mid / max(calories_left, 1)) * 3


def _price_score(price: float | None, budget: float | None) -> float:
    if price is None or budget is None:
        return 2.5
    if price <= budget * 0.5:
        return 5.0
    if price <= budget:
        return 3.5
    return 1.0


def _calorie_fit_score(calorie_min: int, calorie_max: int, calories_left: int | None) -> float:
    if calories_left is None:
        return 2.5
    mid = _calorie_mid(calorie_min, calorie_max)
    if mid <= calories_left:
        return 4.0
    return 1.0


def score_item(
    *,
    goal: GoalType,
    protein_score: int,
    fullness_score: int,
    oil_risk: int,
    carb_risk: int,
    calorie_min: int,
    calorie_max: int,
    price: float | None = None,
    calories_left: int | None = None,
    budget: float | None = None,
) -> float:
    calorie_risk = _calorie_risk(calorie_min, calorie_max, calories_left)
    calorie_density = _calorie_mid(calorie_min, calorie_max) / 500

    match goal:
        case GoalType.CUTTING | GoalType.UNDER_CALORIES:
            return (
                protein_score
                + fullness_score
                - calorie_risk
                - oil_risk
                - carb_risk
            )
        case GoalType.HIGH_PROTEIN:
            return protein_score * 2 + fullness_score - calorie_risk
        case GoalType.BUDGET:
            return (
                _price_score(price, budget)
                + fullness_score
                + _calorie_fit_score(calorie_min, calorie_max, calories_left)
            )
        case GoalType.BULKING:
            return protein_score + calorie_density + fullness_score
        case GoalType.FILLING:
            return fullness_score * 2 + protein_score - oil_risk
        case GoalType.MAINTAIN:
            return protein_score + fullness_score - (oil_risk + carb_risk) / 2
        case _:
            return protein_score + fullness_score - calorie_risk


def derive_reason_codes(
    dish_group: str,
    oil_risk: int,
    carb_risk: int,
    protein_score: int,
    calorie_max: int,
    price: float | None,
    budget: float | None,
) -> list[str]:
    codes: list[str] = []

    if "soup" in dish_group or dish_group.endswith("_broth"):
        codes.append("soup_based")
    if any(token in dish_group for token in ("salad", "slaw", "vegetable_side", "unknown_light")):
        codes.append("high_volume")
    if oil_risk <= 2:
        codes.append("low_oil")
    if "fried_noodle" in dish_group or dish_group.startswith("fried_"):
        codes.append("fried_noodle")
    if any(token in dish_group for token in ("rice", "curry", "bowl", "bibimbap", "porridge")):
        codes.append("large_rice_portion")
    if "curry" in dish_group or "coconut" in dish_group:
        codes.append("coconut_milk")
    if oil_risk >= 4 or carb_risk >= 4:
        codes.append("sauce_uncertainty")
    if protein_score >= 4:
        codes.append("high_protein")
    if calorie_max >= 1000:
        codes.append("high_calorie")
    if price is not None and budget is not None and price <= budget:
        codes.append("budget_friendly")

    return codes
