import base64
import json
from typing import Any

from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from postgrest.exceptions import APIError
from supabase import Client

from app.logging_config import get_logger
from app.models.menu import (
    ActiveMenuResponse,
    MenuItemCreate,
    MenuItemOut,
    MenuPageParseResponse,
    MenuParseRequest,
    MenuParseResponse,
    MenuUploadResponse,
)
from app.services.calorie_service import estimate_calorie_range
from app.services.classify_service import classify_dish
from app.utils.normalize import normalize_dish_name
from app.services.llm import get_vision_llm
from app.utils.llm_retry import friendly_llm_error, invoke_with_retry
from app.utils.hashing import hash_bytes, hash_text

logger = get_logger("menu")


class ParsedMenuItem(BaseModel):
    name: str
    description: str | None = None
    price: float | None = None
    category: str | None = None


class ParsedMenu(BaseModel):
    items: list[ParsedMenuItem] = Field(default_factory=list)
    raw_text: str | None = None


def _deactivate_old_menus(client: Client, restaurant_id: str) -> None:
    client.table("menus").update({"is_active": False}).eq(
        "restaurant_id", restaurant_id
    ).eq("is_active", True).execute()


def _next_menu_version(client: Client, restaurant_id: str) -> int:
    result = (
        client.table("menus")
        .select("menu_version")
        .eq("restaurant_id", restaurant_id)
        .order("menu_version", desc=True)
        .limit(1)
        .execute()
    )
    rows = result.data or []
    return (rows[0]["menu_version"] + 1) if rows else 1


_MENU_ITEM_BASIC_COLUMNS = "id, name, description, price, category"
_MENU_ITEM_CLASSIFIED_COLUMNS = (
    f"{_MENU_ITEM_BASIC_COLUMNS}, "
    "dish_group, meal_course, calorie_min, calorie_max, classification_confidence"
)


def _is_missing_column_error(exc: APIError) -> bool:
    if getattr(exc, "code", None) == "42703":
        return True
    message = str(exc).lower()
    return "does not exist" in message or "does notexist" in message


def _load_menu_items(client: Client, menu_id: str) -> list[MenuItemOut]:
    try:
        result = (
            client.table("menu_items")
            .select(_MENU_ITEM_CLASSIFIED_COLUMNS)
            .eq("menu_id", menu_id)
            .execute()
        )
    except APIError as exc:
        if not _is_missing_column_error(exc):
            raise
        logger.warning(
            "menu_items classification columns missing — run supabase/migrations/002_menu_item_classification.sql"
        )
        result = (
            client.table("menu_items")
            .select(_MENU_ITEM_BASIC_COLUMNS)
            .eq("menu_id", menu_id)
            .execute()
        )
    return [MenuItemOut(**row) for row in (result.data or [])]


def _insert_menu_items(client: Client, rows: list[dict]) -> None:
    try:
        client.table("menu_items").insert(rows).execute()
    except APIError as exc:
        if not _is_missing_column_error(exc):
            raise
        logger.warning(
            "Could not persist classification on menu_items — run supabase/migrations/002_menu_item_classification.sql"
        )
        basic_rows = [
            {
                "menu_id": row["menu_id"],
                "name": row["name"],
                "description": row.get("description"),
                "price": row.get("price"),
                "category": row.get("category"),
            }
            for row in rows
        ]
        client.table("menu_items").insert(basic_rows).execute()


def _classification_for_dish(client: Client, dish_name: str) -> dict:
    classification = classify_dish(client, dish_name)
    estimate = estimate_calorie_range(client, classification["dish_group"])
    return {
        "dish_group": classification["dish_group"],
        "meal_course": estimate["meal_course"],
        "calorie_min": estimate["calorie_min"],
        "calorie_max": estimate["calorie_max"],
        "classification_confidence": classification["confidence"],
    }


def _batch_lookup_mappings(client: Client, dish_names: list[str]) -> dict[str, dict]:
    normalized_names = [normalize_dish_name(name) for name in dish_names if name.strip()]
    if not normalized_names:
        return {}

    result = (
        client.table("dish_name_mappings")
        .select("normalized_dish_name, dish_group, confidence")
        .in_("normalized_dish_name", normalized_names)
        .execute()
    )
    return {row["normalized_dish_name"]: row for row in (result.data or [])}


def _fields_from_template(template: dict, dish_group: str, confidence: str) -> dict:
    meal_course = template.get("meal_course") or "main"
    return {
        "dish_group": dish_group,
        "meal_course": meal_course,
        "calorie_min": template["calorie_min"],
        "calorie_max": template["calorie_max"],
        "classification_confidence": confidence,
    }


def _batch_load_templates(client: Client, dish_groups: list[str]) -> dict[str, dict]:
    if not dish_groups:
        return {}
    result = (
        client.table("dish_templates")
        .select(
            "dish_group, meal_course, calorie_min, calorie_max, confidence_default"
        )
        .in_("dish_group", dish_groups)
        .execute()
    )
    return {row["dish_group"]: row for row in (result.data or [])}


def _hydrate_menu_items(client: Client, items: list[MenuItemOut]) -> list[MenuItemOut]:
    """Fill missing course/calories from dish_name_mappings cache (no LLM)."""
    missing = [item for item in items if not item.meal_course]
    if not missing:
        return items

    mappings = _batch_lookup_mappings(client, [item.name for item in missing])
    if not mappings:
        return items

    dish_groups = list(
        {mapping["dish_group"] for mapping in mappings.values()}
    )
    templates = _batch_load_templates(client, dish_groups)

    hydrated_by_id: dict[str, MenuItemOut] = {}
    backfill_rows: list[dict] = []

    for item in missing:
        mapping = mappings.get(normalize_dish_name(item.name))
        if not mapping:
            continue
        template = templates.get(mapping["dish_group"])
        if not template:
            continue
        fields = _fields_from_template(
            template,
            mapping["dish_group"],
            mapping["confidence"],
        )
        updated = item.model_copy(update=fields)
        hydrated_by_id[item.id] = updated
        backfill_rows.append({"id": item.id, **fields})

    if not hydrated_by_id:
        return items

    logger.info(
        "hydrate menu | filled classification for %d/%d items from mapping cache",
        len(hydrated_by_id),
        len(missing),
    )

    for row in backfill_rows:
        item_id = row.pop("id")
        try:
            client.table("menu_items").update(row).eq("id", item_id).execute()
        except APIError as exc:
            if _is_missing_column_error(exc):
                break
            raise

    return [hydrated_by_id.get(item.id, item) for item in items]


def _parse_menu_image(image_bytes: bytes, mime_type: str) -> ParsedMenu:
    llm = get_vision_llm()
    structured = llm.with_structured_output(ParsedMenu)
    img_b64 = base64.b64encode(image_bytes).decode("utf-8")
    message = HumanMessage(
        content=[
            {
                "type": "text",
                "text": (
                    "Extract every menu item from this restaurant menu image. "
                    "Return name, optional description, price as number, and category. "
                    "Also include raw_text with all visible menu text."
                ),
            },
            {
                "type": "image_url",
                "image_url": {"url": f"data:{mime_type};base64,{img_b64}"},
            },
        ]
    )
    try:
        return invoke_with_retry(
            lambda: structured.invoke([message]),
            label="menu vision parse",
        )
    except Exception as exc:
        raise RuntimeError(friendly_llm_error(exc)) from exc


def _preview_items(parsed: ParsedMenu) -> list[MenuItemOut]:
    return [
        MenuItemOut(
            id="preview",
            name=item.name,
            description=item.description,
            price=item.price,
            category=item.category,
        )
        for item in parsed.items
    ]


async def parse_menu_page(
    client: Client,
    *,
    restaurant_id: str,
    image_bytes: bytes,
    mime_type: str,
    page_index: int = 1,
) -> MenuPageParseResponse:
    """Parse one menu page without persisting the image (one-shot upload flow)."""
    image_hash = hash_bytes(image_bytes)
    logger.info(
        "parse page %d | hash=%s… | calling OpenAI Vision",
        page_index,
        image_hash[:12],
    )
    parsed = _parse_menu_image(image_bytes, mime_type)
    logger.info(
        "parse page %d | LLM returned %d items",
        page_index,
        len(parsed.items),
    )

    return MenuPageParseResponse(
        restaurant_id=restaurant_id,
        image_hash=image_hash,
        page_index=page_index,
        cache_hit=False,
        items=_preview_items(parsed),
        raw_text=parsed.raw_text,
    )


async def upload_and_parse_menu(
    client: Client,
    *,
    restaurant_id: str,
    image_bytes: bytes,
    mime_type: str,
) -> MenuUploadResponse:
    """Single-page upload (legacy). Prefer parse_menu_page for multi-page flow."""
    page = await parse_menu_page(
        client,
        restaurant_id=restaurant_id,
        image_bytes=image_bytes,
        mime_type=mime_type,
        page_index=1,
    )
    return MenuUploadResponse(
        restaurant_id=page.restaurant_id,
        menu_id=None,
        image_hash=page.image_hash,
        cache_hit=page.cache_hit,
        has_parsed_items=len(page.items) > 0,
        items=page.items,
        raw_text=page.raw_text,
    )


def confirm_menu_items(
    client: Client, payload: MenuParseRequest
) -> MenuParseResponse:
    if not payload.items:
        raise ValueError("At least one menu item is required")

    _deactivate_old_menus(client, payload.restaurant_id)
    version = _next_menu_version(client, payload.restaurant_id)
    text_hash = hash_text(payload.raw_text or json.dumps([i.model_dump() for i in payload.items]))
    menu_result = (
        client.table("menus")
        .insert(
            {
                "restaurant_id": payload.restaurant_id,
                "menu_version": version,
                "source_type": "manual_confirm",
                "raw_text": payload.raw_text,
                "normalized_text_hash": text_hash,
                "image_hash": payload.image_hash,
                "is_active": True,
            }
        )
        .execute()
    )
    menu = menu_result.data[0]
    menu_id = menu["id"]

    logger.info("confirm menu | classifying %d items (once at save)", len(payload.items))
    rows = []
    for item in payload.items:
        fields = _classification_for_dish(client, item.name.strip())
        rows.append(
            {
                "menu_id": menu_id,
                "name": item.name.strip(),
                "description": item.description,
                "price": item.price,
                "category": item.category,
                **fields,
            }
        )
    _insert_menu_items(client, rows)
    client.table("menus").update({"is_active": True}).eq("id", menu_id).execute()

    items = _hydrate_menu_items(client, _load_menu_items(client, menu_id))
    return MenuParseResponse(
        restaurant_id=payload.restaurant_id,
        menu_id=menu_id,
        menu_version=menu["menu_version"],
        items=items,
    )


def get_active_menu(client: Client, restaurant_id: str) -> dict[str, Any] | None:
    result = (
        client.table("menus")
        .select("*")
        .eq("restaurant_id", restaurant_id)
        .eq("is_active", True)
        .order("menu_version", desc=True)
        .limit(1)
        .execute()
    )
    rows = result.data or []
    return rows[0] if rows else None


def fetch_active_menu_view(client: Client, restaurant_id: str) -> ActiveMenuResponse | None:
    menu = get_active_menu(client, restaurant_id)
    if not menu:
        return None

    restaurant_result = (
        client.table("restaurants")
        .select("name, city, state")
        .eq("id", restaurant_id)
        .limit(1)
        .execute()
    )
    rows = restaurant_result.data or []
    if not rows:
        return None

    restaurant = rows[0]
    items = _hydrate_menu_items(client, _load_menu_items(client, menu["id"]))
    return ActiveMenuResponse(
        restaurant_id=restaurant_id,
        restaurant_name=restaurant["name"],
        city=restaurant["city"],
        state=restaurant["state"],
        menu_id=menu["id"],
        menu_version=menu["menu_version"],
        items=items,
    )
