from datetime import datetime, timezone

from supabase import Client

from app.models.restaurant import (
    RestaurantCreateRequest,
    RestaurantCreateResponse,
    RestaurantMatch,
    RestaurantSearchRequest,
    RestaurantSearchResponse,
    RestaurantSuggestResponse,
    SavedRestaurantOut,
)
from app.logging_config import get_logger
from app.utils.normalize import normalize_restaurant_name

logger = get_logger("restaurant")


def _get_active_menu(client: Client, restaurant_id: str) -> dict | None:
    result = (
        client.table("menus")
        .select("id")
        .eq("restaurant_id", restaurant_id)
        .eq("is_active", True)
        .order("menu_version", desc=True)
        .limit(1)
        .execute()
    )
    rows = result.data or []
    return rows[0] if rows else None


def search_restaurant(
    client: Client, payload: RestaurantSearchRequest
) -> RestaurantSearchResponse:
    normalized = normalize_restaurant_name(payload.name)
    state = payload.state.upper()

    result = (
        client.table("restaurants")
        .select("id, name, city, state")
        .eq("normalized_name", normalized)
        .eq("city", payload.city.strip())
        .eq("state", state)
        .limit(1)
        .execute()
    )
    rows = result.data or []
    if not rows:
        logger.info("search exact | %s, %s, %s → no match", payload.name, payload.city, state)
        return RestaurantSearchResponse(match=None)

    row = rows[0]
    logger.info("search exact | %s, %s, %s → found %s", payload.name, payload.city, state, row["name"])
    active_menu = _get_active_menu(client, row["id"])
    return RestaurantSearchResponse(
        match=RestaurantMatch(
            restaurant_id=row["id"],
            name=row["name"],
            city=row["city"],
            state=row["state"],
            has_active_menu=active_menu is not None,
            active_menu_id=active_menu["id"] if active_menu else None,
        )
    )


def suggest_restaurants(
    client: Client,
    *,
    state: str,
    city: str = "",
    name: str = "",
    limit: int = 10,
) -> RestaurantSuggestResponse:
    """Partial match search — returns results as the user types."""
    state_code = state.strip().upper()
    if len(state_code) != 2:
        return RestaurantSuggestResponse(results=[])

    logger.info("suggest | state=%s city=%r name=%r", state_code, city, name)
    query = (
        client.table("restaurants")
        .select("id, name, city, state")
        .eq("state", state_code)
    )
    if city.strip():
        query = query.ilike("city", f"%{city.strip()}%")
    if name.strip():
        query = query.ilike("name", f"%{name.strip()}%")

    result = query.order("name").limit(limit).execute()
    matches: list[RestaurantMatch] = []
    for row in result.data or []:
        active_menu = _get_active_menu(client, row["id"])
        matches.append(
            RestaurantMatch(
                restaurant_id=row["id"],
                name=row["name"],
                city=row["city"],
                state=row["state"],
                has_active_menu=active_menu is not None,
                active_menu_id=active_menu["id"] if active_menu else None,
            )
        )
    logger.info("suggest | → %d result(s)", len(matches))
    return RestaurantSuggestResponse(results=matches)


def create_restaurant(
    client: Client, payload: RestaurantCreateRequest
) -> RestaurantCreateResponse:
    normalized = normalize_restaurant_name(payload.name)
    state = payload.state.upper()

    insert_data = {
        "name": payload.name.strip(),
        "normalized_name": normalized,
        "city": payload.city.strip(),
        "state": state,
        "county": payload.county,
        "created_by_user_id": payload.created_by_user_id,
    }

    result = client.table("restaurants").insert(insert_data).execute()
    row = result.data[0]
    logger.info("create | %s, %s, %s → id=%s", payload.name, payload.city, state, row["id"])
    return RestaurantCreateResponse(restaurant_id=row["id"])


def save_restaurant(
    client: Client, *, user_id: str, restaurant_id: str, label: str | None
) -> None:
    now = datetime.now(timezone.utc).isoformat()
    client.table("saved_restaurants").upsert(
        {
            "user_id": user_id,
            "restaurant_id": restaurant_id,
            "label": label,
            "updated_at": now,
        }
    ).execute()


def unsave_restaurant(client: Client, *, user_id: str, restaurant_id: str) -> None:
    client.table("saved_restaurants").delete().eq("user_id", user_id).eq(
        "restaurant_id", restaurant_id
    ).execute()


def is_restaurant_saved(client: Client, *, user_id: str, restaurant_id: str) -> bool:
    result = (
        client.table("saved_restaurants")
        .select("restaurant_id")
        .eq("user_id", user_id)
        .eq("restaurant_id", restaurant_id)
        .limit(1)
        .execute()
    )
    return bool(result.data)


def list_saved_restaurants(client: Client, user_id: str) -> list[SavedRestaurantOut]:
    result = (
        client.table("saved_restaurants")
        .select("restaurant_id, label, restaurants(name, city, state)")
        .eq("user_id", user_id)
        .execute()
    )

    saved: list[SavedRestaurantOut] = []
    for row in result.data or []:
        restaurant = row.get("restaurants") or {}
        restaurant_id = row["restaurant_id"]
        active_menu = _get_active_menu(client, restaurant_id)
        saved.append(
            SavedRestaurantOut(
                restaurant_id=restaurant_id,
                name=restaurant.get("name", ""),
                city=restaurant.get("city", ""),
                state=restaurant.get("state", ""),
                label=row.get("label"),
                has_active_menu=active_menu is not None,
            )
        )
    return saved
