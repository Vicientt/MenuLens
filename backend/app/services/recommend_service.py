from supabase import Client

from app.core.constants import (
    AVOID_SCORE_PERCENTILE,
    BEST_SCORE_PERCENTILE,
    COMBO_COURSE_PRIORITY,
    GoalType,
    MAX_COMBO_ITEMS,
    MAX_RECOMMENDATIONS_PER_COURSE,
    MealCourse,
    RecommendationTier,
)
from app.core.scoring import derive_reason_codes, score_item
from app.models.recommend import (
    ComboRecommendation,
    CourseRecommendations,
    RankedItem,
    RecommendRequest,
    RecommendResponse,
)
from app.services.calorie_service import estimate_calorie_range
from app.services.classify_service import classify_dish
from app.services.explain_service import generate_explanation
from app.logging_config import get_logger
from app.services.menu_service import get_active_menu

logger = get_logger("recommend")

_MENU_ITEM_RECOMMEND_COLUMNS = (
    "id, name, price, dish_group, meal_course, "
    "calorie_min, calorie_max, classification_confidence"
)


def _assign_tiers(scored: list[RankedItem]) -> list[RankedItem]:
    if not scored:
        return scored

    scores = sorted(item.score for item in scored)
    best_threshold = scores[int(len(scores) * BEST_SCORE_PERCENTILE)]
    avoid_threshold = scores[int(len(scores) * AVOID_SCORE_PERCENTILE)]

    tiered: list[RankedItem] = []
    for item in scored:
        if item.score >= best_threshold:
            tier = RecommendationTier.BEST
        elif item.score <= avoid_threshold:
            tier = RecommendationTier.AVOID
        else:
            tier = RecommendationTier.OKAY
        tiered.append(item.model_copy(update={"tier": tier.value}))
    return tiered


def _constraints_active(payload: RecommendRequest) -> bool:
    return payload.calories_left is not None or payload.budget is not None


def _validate_recommend_request(payload: RecommendRequest) -> None:
    if payload.goal in (GoalType.CUTTING, GoalType.UNDER_CALORIES):
        if payload.calories_left is None:
            raise ValueError("Calories left is required for this goal.")
        if payload.calories_left <= 0:
            raise ValueError("Calories left must be greater than 0.")
    if payload.goal == GoalType.BUDGET:
        if payload.budget is None:
            raise ValueError("Budget is required for this goal.")
        if payload.budget <= 0:
            raise ValueError("Budget must be greater than 0.")
    if payload.calories_left is not None and payload.calories_left <= 0:
        raise ValueError("Calories left must be greater than 0.")
    if payload.budget is not None and payload.budget <= 0:
        raise ValueError("Budget must be greater than 0.")


def _batch_load_templates(client: Client, dish_groups: list[str]) -> dict[str, dict]:
    if not dish_groups:
        return {}
    result = (
        client.table("dish_templates")
        .select(
            "dish_group, protein_score, fullness_score, oil_risk, carb_risk, confidence_default"
        )
        .in_("dish_group", dish_groups)
        .execute()
    )
    return {row["dish_group"]: row for row in (result.data or [])}


def _item_has_stored_classification(item: dict) -> bool:
    return bool(item.get("dish_group")) and item.get("calorie_min") is not None


def _build_ranked_item(
    *,
    item: dict,
    payload: RecommendRequest,
    dish_group: str,
    meal_course: str,
    calorie_min: int,
    calorie_max: int,
    confidence: str,
    template: dict,
) -> RankedItem:
    price = float(item["price"]) if item.get("price") is not None else None
    score = score_item(
        goal=payload.goal,
        protein_score=template["protein_score"],
        fullness_score=template["fullness_score"],
        oil_risk=template["oil_risk"],
        carb_risk=template["carb_risk"],
        calorie_min=calorie_min,
        calorie_max=calorie_max,
        price=price,
        calories_left=payload.calories_left,
        budget=payload.budget,
    )
    reason_codes = derive_reason_codes(
        dish_group=dish_group,
        oil_risk=template["oil_risk"],
        carb_risk=template["carb_risk"],
        protein_score=template["protein_score"],
        calorie_max=calorie_max,
        price=price,
        budget=payload.budget,
    )
    return RankedItem(
        menu_item_id=item["id"],
        name=item["name"],
        dish_group=dish_group,
        meal_course=meal_course,
        calorie_min=calorie_min,
        calorie_max=calorie_max,
        confidence=confidence,
        score=round(score, 2),
        tier=RecommendationTier.OKAY.value,
        reason_codes=reason_codes,
        price=price,
    )


def _rank_menu_items(
    client: Client, menu_items: list[dict], payload: RecommendRequest
) -> list[RankedItem]:
    """Use classification stored on menu_items at publish time; classify only if missing."""
    fallback_items = [item for item in menu_items if not _item_has_stored_classification(item)]
    if fallback_items:
        logger.warning(
            "recommend | %d/%d items missing classification — classifying on the fly",
            len(fallback_items),
            len(menu_items),
        )
        for item in fallback_items:
            classification = classify_dish(client, item["name"])
            estimate = estimate_calorie_range(client, classification["dish_group"])
            item["dish_group"] = classification["dish_group"]
            item["meal_course"] = estimate["meal_course"]
            item["calorie_min"] = estimate["calorie_min"]
            item["calorie_max"] = estimate["calorie_max"]
            item["classification_confidence"] = classification["confidence"]

    dish_groups = list({item["dish_group"] for item in menu_items if item.get("dish_group")})
    templates = _batch_load_templates(client, dish_groups)

    ranked: list[RankedItem] = []
    for item in menu_items:
        dish_group = item["dish_group"]
        template = templates.get(dish_group)
        if not template:
            logger.warning("recommend | no template for %r — skipping", dish_group)
            continue
        ranked.append(
            _build_ranked_item(
                item=item,
                payload=payload,
                dish_group=dish_group,
                meal_course=item.get("meal_course") or MealCourse.MAIN.value,
                calorie_min=int(item["calorie_min"]),
                calorie_max=int(item["calorie_max"]),
                confidence=item.get("classification_confidence")
                or template["confidence_default"],
                template=template,
            )
        )
    return ranked


def _item_fits_standalone(
    item: RankedItem,
    *,
    calories_left: int | None,
    budget: float | None,
) -> bool:
    if calories_left is not None and item.calorie_max > calories_left:
        return False
    if budget is not None:
        if item.price is None:
            return False
        if item.price > budget:
            return False
    return True


def _empty_combo(stopped_reason: str) -> ComboRecommendation:
    return ComboRecommendation(
        items=[],
        total_calorie_min=0,
        total_calorie_max=0,
        total_price=None,
        stopped_reason=stopped_reason,
    )


def _has_fitting_options(ranked: list[RankedItem], payload: RecommendRequest) -> bool:
    eligible = [
        item
        for item in ranked
        if item.tier != RecommendationTier.AVOID.value
    ]
    if not _constraints_active(payload):
        return bool(eligible)
    return any(
        _item_fits_standalone(
            item,
            calories_left=payload.calories_left,
            budget=payload.budget,
        )
        for item in eligible
    )


def _apply_no_suggestions_when_unavailable(
    *,
    combo: ComboRecommendation,
    by_course: list[CourseRecommendations],
    payload: RecommendRequest,
) -> tuple[ComboRecommendation, list[CourseRecommendations]]:
    """Under calorie/budget limits: if combo cannot be built, suggest nothing."""
    if not _constraints_active(payload):
        return combo, by_course
    if combo.items:
        return combo, by_course
    return (
        _empty_combo(
            "No dishes meet your calorie or budget limits — nothing to suggest."
        ),
        [],
    )


def _group_by_course(
    ranked: list[RankedItem], payload: RecommendRequest
) -> list[CourseRecommendations]:
    grouped: list[CourseRecommendations] = []
    constraints = _constraints_active(payload)
    for course in COMBO_COURSE_PRIORITY:
        items = [
            item
            for item in ranked
            if item.meal_course == course.value
            and item.tier != RecommendationTier.AVOID.value
            and (
                not constraints
                or _item_fits_standalone(
                    item,
                    calories_left=payload.calories_left,
                    budget=payload.budget,
                )
            )
        ][:MAX_RECOMMENDATIONS_PER_COURSE]
        if items:
            grouped.append(CourseRecommendations(meal_course=course.value, items=items))
    return grouped


def _fits_combo_limits(
    item: RankedItem,
    *,
    calories_used_max: int,
    price_used: float,
    calories_left: int | None,
    budget: float | None,
) -> bool:
    if calories_left is not None and calories_used_max + item.calorie_max > calories_left:
        return False
    if budget is not None:
        if item.price is None:
            return False
        if price_used + item.price > budget:
            return False
    return True


def _build_combo(ranked: list[RankedItem], payload: RecommendRequest) -> ComboRecommendation:
    constraints = _constraints_active(payload)

    if constraints:
        main_candidates = [
            item
            for item in ranked
            if item.meal_course == MealCourse.MAIN.value
            and item.tier != RecommendationTier.AVOID.value
        ]
        if not any(
            _item_fits_standalone(
                item,
                calories_left=payload.calories_left,
                budget=payload.budget,
            )
            for item in main_candidates
        ):
            return _empty_combo(
                "No main dish meets your calorie or budget limits — nothing to suggest."
            )

    combo_items: list[RankedItem] = []
    total_calorie_min = 0
    total_calorie_max = 0
    total_price = 0.0
    has_unknown_price = False
    stopped_reason: str | None = None

    for course in COMBO_COURSE_PRIORITY:
        if len(combo_items) >= MAX_COMBO_ITEMS:
            break

        course_items = [
            item
            for item in ranked
            if item.meal_course == course.value
            and item.tier != RecommendationTier.AVOID.value
        ]
        if not course_items:
            continue

        selected = next(
            (
                item
                for item in course_items
                if _fits_combo_limits(
                    item,
                    calories_used_max=total_calorie_max,
                    price_used=total_price,
                    calories_left=payload.calories_left,
                    budget=payload.budget,
                )
            ),
            None,
        )
        if selected is None:
            if combo_items:
                stopped_reason = (
                    f"No more items fit within your remaining calories or budget "
                    f"(stopped before {course.value})."
                )
            elif constraints:
                stopped_reason = (
                    f"No {course.value} item fits your calorie or budget limits."
                )
            break

        combo_items.append(selected)
        total_calorie_min += selected.calorie_min
        total_calorie_max += selected.calorie_max
        if selected.price is None:
            has_unknown_price = True
        else:
            total_price += selected.price

    return ComboRecommendation(
        items=combo_items,
        total_calorie_min=total_calorie_min,
        total_calorie_max=total_calorie_max,
        total_price=None if has_unknown_price else round(total_price, 2),
        stopped_reason=stopped_reason,
    )


def recommend_menu(client: Client, payload: RecommendRequest) -> RecommendResponse:
    _validate_recommend_request(payload)

    menu = None
    if payload.menu_id:
        result = client.table("menus").select("*").eq("id", payload.menu_id).limit(1).execute()
        menu = result.data[0] if result.data else None
    if not menu:
        menu = get_active_menu(client, payload.restaurant_id)
    if not menu:
        raise ValueError("No active menu found for this restaurant")

    logger.info(
        "recommend | goal=%s | scoring published menu %s",
        payload.goal.value,
        menu["id"][:8],
    )
    items_result = (
        client.table("menu_items")
        .select(_MENU_ITEM_RECOMMEND_COLUMNS)
        .eq("menu_id", menu["id"])
        .execute()
    )
    menu_items = items_result.data or []
    if not menu_items:
        raise ValueError("Menu has no items")

    ranked = _rank_menu_items(client, menu_items, payload)
    if not ranked:
        raise ValueError("No scorable menu items found")

    ranked.sort(key=lambda x: x.score, reverse=True)
    tiered = _assign_tiers(ranked)
    best = [i for i in tiered if i.tier == RecommendationTier.BEST.value]
    okay = [i for i in tiered if i.tier == RecommendationTier.OKAY.value]
    avoid = [i for i in tiered if i.tier == RecommendationTier.AVOID.value]
    by_course = _group_by_course(tiered, payload)
    combo = _build_combo(tiered, payload)
    constraints_active = _constraints_active(payload)

    if constraints_active and not _has_fitting_options(tiered, payload):
        combo = _empty_combo(
            "No dishes meet your calorie or budget limits — nothing to suggest."
        )
        by_course = []
    else:
        combo, by_course = _apply_no_suggestions_when_unavailable(
            combo=combo,
            by_course=by_course,
            payload=payload,
        )

    explanation = generate_explanation(
        goal=payload.goal,
        combo=combo,
        by_course=by_course,
        best=best,
        okay=okay,
        avoid=avoid,
        calories_left=payload.calories_left,
        budget=payload.budget,
        constraints_active=constraints_active,
    )

    logger.info(
        "recommend | done | combo=%d by_course=%d | items_scored=%d",
        len(combo.items),
        sum(len(g.items) for g in by_course),
        len(ranked),
    )

    return RecommendResponse(
        restaurant_id=payload.restaurant_id,
        menu_id=menu["id"],
        goal=payload.goal,
        best=best,
        okay=okay,
        avoid=avoid,
        by_course=by_course,
        combo=combo,
        explanation=explanation,
    )
