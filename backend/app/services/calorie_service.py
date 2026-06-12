from supabase import Client

from app.core.constants import DISH_GROUP_COURSE_FALLBACK, MealCourse


class DishTemplateNotFoundError(Exception):
    pass


def get_dish_template(client: Client, dish_group: str) -> dict:
    result = (
        client.table("dish_templates")
        .select("*")
        .eq("dish_group", dish_group)
        .limit(1)
        .execute()
    )
    rows = result.data or []
    if not rows:
        raise DishTemplateNotFoundError(f"No template for dish_group: {dish_group}")
    return rows[0]


def estimate_calorie_range(client: Client, dish_group: str) -> dict:
    template = get_dish_template(client, dish_group)
    meal_course = template.get("meal_course") or DISH_GROUP_COURSE_FALLBACK.get(
        dish_group,
        MealCourse.MAIN,
    )
    course_value = meal_course.value if isinstance(meal_course, MealCourse) else meal_course
    return {
        "calorie_min": template["calorie_min"],
        "calorie_max": template["calorie_max"],
        "confidence": template["confidence_default"],
        "protein_score": template["protein_score"],
        "fullness_score": template["fullness_score"],
        "oil_risk": template["oil_risk"],
        "carb_risk": template["carb_risk"],
        "meal_course": course_value,
    }
