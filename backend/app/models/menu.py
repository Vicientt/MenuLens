from pydantic import BaseModel, Field


class MenuItemCreate(BaseModel):
    name: str = Field(min_length=1)
    description: str | None = None
    price: float | None = None
    category: str | None = None


class MenuItemOut(MenuItemCreate):
    id: str
    dish_group: str | None = None
    meal_course: str | None = None
    calorie_min: int | None = None
    calorie_max: int | None = None
    classification_confidence: str | None = None


class MenuUploadResponse(BaseModel):
    restaurant_id: str
    menu_id: str | None = None
    image_hash: str
    cache_hit: bool
    has_parsed_items: bool
    items: list[MenuItemOut] = Field(default_factory=list)
    raw_text: str | None = None


class MenuPageParseResponse(BaseModel):
    """Single menu page parse — no menu row created until confirm."""
    restaurant_id: str
    image_hash: str
    page_index: int
    cache_hit: bool
    items: list[MenuItemOut] = Field(default_factory=list)
    raw_text: str | None = None


class MenuParseRequest(BaseModel):
    restaurant_id: str
    items: list[MenuItemCreate]
    raw_text: str | None = None
    image_hash: str | None = None


class MenuParseResponse(BaseModel):
    restaurant_id: str
    menu_id: str
    menu_version: int
    items: list[MenuItemOut]


class ActiveMenuResponse(BaseModel):
    restaurant_id: str
    restaurant_name: str
    city: str
    state: str
    menu_id: str
    menu_version: int
    items: list[MenuItemOut] = Field(default_factory=list)
