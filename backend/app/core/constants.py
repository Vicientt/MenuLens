from enum import StrEnum


class GoalType(StrEnum):
    CUTTING = "cutting"
    MAINTAIN = "maintain"
    BULKING = "bulking"
    HIGH_PROTEIN = "high_protein"
    UNDER_CALORIES = "under_calories"
    BUDGET = "budget"
    FILLING = "filling"


class ConfidenceLevel(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RecommendationTier(StrEnum):
    BEST = "best"
    OKAY = "okay"
    AVOID = "avoid"


class MealCourse(StrEnum):
    MAIN = "main"
    DRINK = "drink"
    DESSERT = "dessert"
    APPETIZER = "appetizer"
    OTHER = "other"


# Score thresholds for tier assignment (relative to sorted scores)
BEST_SCORE_PERCENTILE = 0.7
AVOID_SCORE_PERCENTILE = 0.3

# Calorie bucket width for recommendation cache keys
CALORIE_BUCKET_SIZE = 100

# Per-course recommendation limits and combo order.
MAX_RECOMMENDATIONS_PER_COURSE = 3
# Combo: at most one item per course group, up to 4 items total; stops when limits exceeded.
MAX_COMBO_ITEMS = 4
COMBO_COURSE_PRIORITY = (
    MealCourse.MAIN,
    MealCourse.DRINK,
    MealCourse.DESSERT,
    MealCourse.APPETIZER,
    MealCourse.OTHER,
)

# Fallback course mapping when a generated template does not include meal_course yet.
DISH_GROUP_COURSE_FALLBACK = {
    "soup": MealCourse.APPETIZER,
    "clear_soup": MealCourse.APPETIZER,
    "cream_soup": MealCourse.APPETIZER,
    "salad_or_light_side": MealCourse.APPETIZER,
    "green_salad_light": MealCourse.APPETIZER,
    "salad_with_protein": MealCourse.MAIN,
    "salad_creamy_dressing": MealCourse.APPETIZER,
    "slaw": MealCourse.APPETIZER,
    "vegetable_side": MealCourse.APPETIZER,
    "seaweed_salad": MealCourse.APPETIZER,
    "fresh_roll_or_summer_roll": MealCourse.APPETIZER,
    "fried_appetizer": MealCourse.APPETIZER,
    "dumpling_steamed": MealCourse.APPETIZER,
    "dumpling_fried": MealCourse.APPETIZER,
    "fries_or_potato_side": MealCourse.APPETIZER,
    "rice_side": MealCourse.OTHER,
    "noodle_side": MealCourse.OTHER,
    "bread_side": MealCourse.OTHER,
    "sauce_or_dip": MealCourse.OTHER,
    "dessert": MealCourse.DESSERT,
    "cake_pastry": MealCourse.DESSERT,
    "ice_cream": MealCourse.DESSERT,
    "fried_dessert": MealCourse.DESSERT,
    "sweet_rice_dessert": MealCourse.DESSERT,
    "custard_pudding": MealCourse.DESSERT,
    "cookie_brownie": MealCourse.DESSERT,
    "fruit_dessert": MealCourse.DESSERT,
    "drink": MealCourse.DRINK,
    "zero_calorie_drink": MealCourse.DRINK,
    "sweetened_drink": MealCourse.DRINK,
    "milk_tea_boba": MealCourse.DRINK,
    "smoothie": MealCourse.DRINK,
    "coffee_milk_sugar": MealCourse.DRINK,
    "alcohol_cocktail": MealCourse.DRINK,
    "beer_wine": MealCourse.DRINK,
    "side_starch": MealCourse.OTHER,
    "unknown_light": MealCourse.OTHER,
    "unknown_mixed_entree": MealCourse.MAIN,
    "unknown_high_risk": MealCourse.MAIN,
}


# Reason codes emitted by the recommendation engine (fed to explanation LLM)
REASON_CODES = frozenset(
    {
        "soup_based",
        "high_volume",
        "low_oil",
        "fried_noodle",
        "large_rice_portion",
        "coconut_milk",
        "sauce_uncertainty",
        "high_protein",
        "high_calorie",
        "budget_friendly",
    }
)
