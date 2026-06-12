from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import get_current_user_id
from app.db.supabase_client import get_supabase
from app.models.recommend import RecommendRequest, RecommendResponse
from app.services import recommend_service

router = APIRouter(prefix="/recommend", tags=["recommend"])


@router.post("/menu", response_model=RecommendResponse)
async def recommend_menu(
    payload: RecommendRequest,
    _user_id: str = Depends(get_current_user_id),
) -> RecommendResponse:
    client = get_supabase()
    try:
        return recommend_service.recommend_menu(client, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
