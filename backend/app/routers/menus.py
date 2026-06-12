from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile

from app.db.supabase_client import get_supabase
from app.models.menu import (
    ActiveMenuResponse,
    MenuPageParseResponse,
    MenuParseRequest,
    MenuParseResponse,
    MenuUploadResponse,
)
from app.services import menu_service

router = APIRouter(prefix="/menus", tags=["menus"])

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.get("/active", response_model=ActiveMenuResponse)
async def get_active_menu_view(
    restaurant_id: str = Query(..., min_length=1),
) -> ActiveMenuResponse:
    client = get_supabase()
    menu = menu_service.fetch_active_menu_view(client, restaurant_id)
    if not menu:
        raise HTTPException(status_code=404, detail="No active menu for this restaurant")
    return menu


@router.post("/parse-page", response_model=MenuPageParseResponse)
async def parse_menu_page(
    restaurant_id: str = Form(...),
    page_index: int = Form(1),
    file: UploadFile = File(...),
) -> MenuPageParseResponse:
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, and WebP images are supported")

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file upload")

    client = get_supabase()
    try:
        return await menu_service.parse_menu_page(
            client,
            restaurant_id=restaurant_id,
            image_bytes=image_bytes,
            mime_type=file.content_type or "image/jpeg",
            page_index=page_index,
        )
    except RuntimeError as exc:
        status = 429 if "quota" in str(exc).lower() else 503
        raise HTTPException(status_code=status, detail=str(exc)) from exc
    except Exception as exc:
        detail = str(exc)
        status = 429 if "429" in detail or "RESOURCE_EXHAUSTED" in detail else 500
        raise HTTPException(status_code=status, detail=detail) from exc


@router.post("/upload", response_model=MenuUploadResponse)
async def upload_menu(
    restaurant_id: str = Form(...),
    file: UploadFile = File(...),
) -> MenuUploadResponse:
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, and WebP images are supported")

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file upload")

    client = get_supabase()
    try:
        return await menu_service.upload_and_parse_menu(
            client,
            restaurant_id=restaurant_id,
            image_bytes=image_bytes,
            mime_type=file.content_type or "image/jpeg",
        )
    except RuntimeError as exc:
        status = 429 if "quota" in str(exc).lower() else 503
        raise HTTPException(status_code=status, detail=str(exc)) from exc
    except Exception as exc:
        detail = str(exc)
        status = 429 if "429" in detail or "RESOURCE_EXHAUSTED" in detail else 500
        raise HTTPException(status_code=status, detail=detail) from exc


@router.post("/parse", response_model=MenuParseResponse)
async def confirm_menu(payload: MenuParseRequest) -> MenuParseResponse:
    client = get_supabase()
    try:
        return menu_service.confirm_menu_items(client, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
