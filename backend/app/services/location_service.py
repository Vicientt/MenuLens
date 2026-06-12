from supabase import Client

from app.models.location import UsCityListResponse, UsCityOut, UsStateListResponse, UsStateOut


def list_states(client: Client, *, query: str = "", limit: int = 60) -> UsStateListResponse:
    db = client.table("us_states").select("code, name")
    q = query.strip()
    if q:
        if len(q) == 2:
            db = db.eq("code", q.upper())
        else:
            db = db.or_(f"name.ilike.%{q}%,code.ilike.%{q}%")
    result = db.order("name").limit(limit).execute()
    rows = result.data or []
    return UsStateListResponse(
        results=[UsStateOut(code=row["code"], name=row["name"]) for row in rows]
    )


def list_cities(
    client: Client,
    *,
    state_code: str,
    query: str = "",
    limit: int = 25,
) -> UsCityListResponse:
    code = state_code.strip().upper()
    db = (
        client.table("us_cities")
        .select("geoid, state_code, name, census_name")
        .eq("state_code", code)
    )
    q = query.strip()
    if q:
        db = db.ilike("name", f"%{q}%")
    result = db.order("name").limit(limit).execute()
    rows = result.data or []
    return UsCityListResponse(
        state_code=code,
        results=[
            UsCityOut(
                geoid=row["geoid"],
                state_code=row["state_code"],
                name=row["name"],
                census_name=row["census_name"],
            )
            for row in rows
        ],
    )
