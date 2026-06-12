from app.core.constants import GoalType
from app.logging_config import get_logger
from app.models.recommend import ComboRecommendation, CourseRecommendations, RankedItem
from app.services.llm import get_text_llm
from app.utils.llm_retry import invoke_with_retry

logger = get_logger("explain")


def _no_match_message(*, calories_left: int | None, budget: float | None) -> str:
    parts: list[str] = []
    if calories_left is not None:
        parts.append(f"at most {calories_left} calories")
    if budget is not None:
        parts.append(f"a budget of ${budget:.0f}")
    if len(parts) == 2:
        detail = f"{parts[0]} and {parts[1]}"
    elif parts:
        detail = parts[0]
    else:
        detail = "your limits"
    return (
        f"No dishes on this menu meet your conditions ({detail}). "
        "Try increasing your calorie or budget limit, or choose another goal."
    )


def generate_explanation(
    *,
    goal: GoalType,
    combo: ComboRecommendation,
    by_course: list[CourseRecommendations],
    best: list[RankedItem],
    okay: list[RankedItem],
    avoid: list[RankedItem],
    calories_left: int | None,
    budget: float | None,
    constraints_active: bool,
) -> str:
    has_course_picks = any(group.items for group in by_course)
    if constraints_active and not combo.items and not has_course_picks:
        logger.info("explain | no items fit constraints — skipping LLM")
        return _no_match_message(calories_left=calories_left, budget=budget)

    llm = get_text_llm()
    combo_lines = [
        f"- {item.name}: {item.calorie_min}-{item.calorie_max} cal"
        + (f", ${item.price:.2f}" if item.price is not None else "")
        for item in combo.items
    ]
    best_lines = [
        f"- {item.name}: {item.calorie_min}-{item.calorie_max} cal, "
        f"reasons: {', '.join(item.reason_codes) or 'n/a'}"
        for item in best[:3]
    ]
    avoid_lines = [f"- {item.name}" for item in avoid[:3]]
    context = (
        f"Goal: {goal.value}\n"
        f"Calories left: {calories_left if calories_left is not None else 'not specified'}\n"
        f"Budget: {budget if budget is not None else 'not specified'}\n"
        f"Suggested combo ({len(combo.items)} item(s), max 1 per course, up to 4 total):\n"
        + ("\n".join(combo_lines) if combo_lines else "- none\n")
        + f"Best choices:\n"
        + "\n".join(best_lines)
        + "\n"
        f"Avoid today:\n"
        + "\n".join(avoid_lines)
        + "\n"
        "Write 2-4 sentences explaining why the suggested combo and best choices fit the goal. "
        "If the combo has only one item, say that adding another would exceed calories or budget. "
        "Do not invent exact calorie numbers beyond the ranges given. "
        "Do not change the ranking or suggest items not listed above."
    )
    logger.info(
        "explain | goal=%s | combo=%d best=%d → calling OpenAI",
        goal.value,
        len(combo.items),
        len(best),
    )
    response = invoke_with_retry(
        lambda: llm.invoke(context),
        label="explanation",
    )
    text = response.content if hasattr(response, "content") else str(response)
    logger.info("explain | done (%d chars)", len(text))
    return text
