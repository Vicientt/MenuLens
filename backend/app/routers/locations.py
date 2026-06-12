from fastapi import APIRouter, Query

from app.db.supabase_client import get_supabase
from app.models.location import UsCityListResponse, UsStateListResponse
from app.services import location_service

router = APIRouter(prefix="/locations", tags=["locations"])


@router.get("/states", response_model=UsStateListResponse)
async def get_states(
    q: str = Query("", description="Filter by state name or 2-letter code"),
    limit: int = Query(60, ge=1, le=100),
) -> UsStateListResponse:
    client = get_supabase()
    return location_service.list_states(client, query=q, limit=limit)


@router.get("/cities", response_model=UsCityListResponse)
async def get_cities(
    state: str = Query(..., min_length=2, max_length=2, description="US state code"),
    q: str = Query("", description="Filter city name"),
    limit: int = Query(25, ge=1, le=100),
) -> UsCityListResponse:
    client = get_supabase()
    return location_service.list_cities(client, state_code=state, query=q, limit=limit)
