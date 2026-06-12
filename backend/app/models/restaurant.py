from pydantic import BaseModel, Field


class RestaurantSearchRequest(BaseModel):
    name: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(min_length=2, max_length=2)
    county: str | None = None


class RestaurantMatch(BaseModel):
    restaurant_id: str
    name: str
    city: str
    state: str
    has_active_menu: bool
    active_menu_id: str | None = None


class RestaurantSearchResponse(BaseModel):
    match: RestaurantMatch | None = None


class RestaurantSuggestResponse(BaseModel):
    results: list[RestaurantMatch] = Field(default_factory=list)


class RestaurantCreateRequest(BaseModel):
    name: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(min_length=2, max_length=2)
    county: str | None = None
    created_by_user_id: str | None = None


class RestaurantCreateResponse(BaseModel):
    restaurant_id: str


class SaveRestaurantRequest(BaseModel):
    restaurant_id: str
    label: str | None = None


class SavedRestaurantOut(BaseModel):
    restaurant_id: str
    name: str
    city: str
    state: str
    label: str | None = None
    has_active_menu: bool


class SavedStatusResponse(BaseModel):
    restaurant_id: str
    saved: bool
