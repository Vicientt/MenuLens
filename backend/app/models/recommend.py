from pydantic import BaseModel, Field

from app.core.constants import GoalType


class RecommendRequest(BaseModel):
    restaurant_id: str
    goal: GoalType
    calories_left: int | None = Field(default=None, gt=0)
    budget: float | None = Field(default=None, gt=0)
    menu_id: str | None = None


class RankedItem(BaseModel):
    menu_item_id: str
    name: str
    dish_group: str
    meal_course: str = "main"
    calorie_min: int
    calorie_max: int
    confidence: str
    score: float
    tier: str
    reason_codes: list[str] = Field(default_factory=list)
    price: float | None = None


class CourseRecommendations(BaseModel):
    meal_course: str
    items: list[RankedItem] = Field(default_factory=list)


class ComboRecommendation(BaseModel):
    items: list[RankedItem] = Field(default_factory=list)
    total_calorie_min: int = 0
    total_calorie_max: int = 0
    total_price: float | None = None
    stopped_reason: str | None = None


class RecommendResponse(BaseModel):
    restaurant_id: str
    menu_id: str
    goal: GoalType
    best: list[RankedItem]
    okay: list[RankedItem]
    avoid: list[RankedItem]
    by_course: list[CourseRecommendations] = Field(default_factory=list)
    combo: ComboRecommendation | None = None
    explanation: str
