from pydantic import BaseModel, Field


class UsStateOut(BaseModel):
    code: str
    name: str


class UsCityOut(BaseModel):
    geoid: str
    state_code: str
    name: str
    census_name: str


class UsStateListResponse(BaseModel):
    results: list[UsStateOut] = Field(default_factory=list)


class UsCityListResponse(BaseModel):
    state_code: str
    results: list[UsCityOut] = Field(default_factory=list)
