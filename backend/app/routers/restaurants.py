from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.auth import get_current_user_id
from app.db.supabase_client import get_supabase
from app.models.restaurant import (
    RestaurantCreateRequest,
    RestaurantCreateResponse,
    RestaurantSearchRequest,
    RestaurantSearchResponse,
    RestaurantSuggestResponse,
    SavedRestaurantOut,
    SavedStatusResponse,
    SaveRestaurantRequest,
)
from app.services import restaurant_service

router = APIRouter(prefix="/restaurants", tags=["restaurants"])


@router.get("/suggest", response_model=RestaurantSuggestResponse)
async def suggest_restaurants(
    state: str = Query(..., min_length=2, max_length=2),
    city: str = Query(""),
    name: str = Query(""),
) -> RestaurantSuggestResponse:
    client = get_supabase()
    return restaurant_service.suggest_restaurants(
        client, state=state, city=city, name=name
    )


@router.post("/search", response_model=RestaurantSearchResponse)
async def search_restaurant(payload: RestaurantSearchRequest) -> RestaurantSearchResponse:
    client = get_supabase()
    return restaurant_service.search_restaurant(client, payload)


@router.post("/create", response_model=RestaurantCreateResponse)
async def create_restaurant(payload: RestaurantCreateRequest) -> RestaurantCreateResponse:
    client = get_supabase()
    try:
        return restaurant_service.create_restaurant(client, payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/save")
async def save_restaurant(
    payload: SaveRestaurantRequest,
    user_id: str = Depends(get_current_user_id),
) -> dict[str, str]:
    client = get_supabase()
    restaurant_service.save_restaurant(
        client,
        user_id=user_id,
        restaurant_id=payload.restaurant_id,
        label=payload.label,
    )
    return {"status": "saved"}


@router.delete("/save")
async def unsave_restaurant(
    restaurant_id: str = Query(...),
    user_id: str = Depends(get_current_user_id),
) -> dict[str, str]:
    client = get_supabase()
    restaurant_service.unsave_restaurant(
        client, user_id=user_id, restaurant_id=restaurant_id
    )
    return {"status": "unsaved"}


@router.get("/saved-status", response_model=SavedStatusResponse)
async def get_saved_status(
    restaurant_id: str = Query(...),
    user_id: str = Depends(get_current_user_id),
) -> SavedStatusResponse:
    client = get_supabase()
    saved = restaurant_service.is_restaurant_saved(
        client, user_id=user_id, restaurant_id=restaurant_id
    )
    return SavedStatusResponse(restaurant_id=restaurant_id, saved=saved)


@router.get("/saved", response_model=list[SavedRestaurantOut])
async def list_saved(
    user_id: str = Depends(get_current_user_id),
) -> list[SavedRestaurantOut]:
    client = get_supabase()
    return restaurant_service.list_saved_restaurants(client, user_id)
