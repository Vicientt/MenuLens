from pydantic import BaseModel, Field
from supabase import Client

from app.logging_config import get_logger
from app.services.llm import get_text_llm
from app.utils.llm_retry import invoke_with_retry
from app.utils.normalize import normalize_dish_name

logger = get_logger("classify")


class DishClassification(BaseModel):
    dish_group: str = Field(description="One dish group from the allowed list")
    confidence: str = Field(description="high, medium, or low")


def _get_allowed_groups(client: Client) -> list[str]:
    result = client.table("dish_templates").select("dish_group").execute()
    return [row["dish_group"] for row in (result.data or [])]


def _lookup_mapping(client: Client, dish_name: str) -> dict | None:
    normalized = normalize_dish_name(dish_name)
    result = (
        client.table("dish_name_mappings")
        .select("dish_group, confidence")
        .eq("normalized_dish_name", normalized)
        .limit(1)
        .execute()
    )
    rows = result.data or []
    return rows[0] if rows else None


def _save_mapping(
    client: Client,
    *,
    dish_name: str,
    dish_group: str,
    confidence: str,
    source: str,
) -> None:
    normalized = normalize_dish_name(dish_name)
    client.table("dish_name_mappings").upsert(
        {
            "dish_name": dish_name.strip(),
            "normalized_dish_name": normalized,
            "dish_group": dish_group,
            "confidence": confidence,
            "source": source,
        },
        on_conflict="normalized_dish_name",
    ).execute()


def lookup_dish_mapping(client: Client, dish_name: str) -> dict | None:
    """Return cached mapping only — no LLM call."""
    return _lookup_mapping(client, dish_name)


def classify_dish(client: Client, dish_name: str) -> dict:
    """Cache-first classification. LLM only for unknown dishes."""
    existing = _lookup_mapping(client, dish_name)
    if existing:
        logger.info("classify | %r → %s (cache, no LLM)", dish_name, existing["dish_group"])
        return {
            "dish_group": existing["dish_group"],
            "confidence": existing["confidence"],
            "source": "cache",
        }

    allowed = _get_allowed_groups(client)
    if not allowed:
        raise RuntimeError("dish_templates table is empty — run seed script first")

    llm = get_text_llm()
    structured = llm.with_structured_output(DishClassification)
    prompt = (
        f"Classify the restaurant dish '{dish_name}' into exactly one group "
        f"from this list: {', '.join(allowed)}. "
        "Base the choice on cooking method and dish structure, not brand."
    )
    logger.info("classify | %r → calling OpenAI (unknown dish)", dish_name)
    result: DishClassification = invoke_with_retry(
        lambda: structured.invoke(prompt),
        label=f"classify:{dish_name[:30]}",
    )
    logger.info("classify | %r → %s (llm)", dish_name, result.dish_group)

    if result.dish_group not in allowed:
        result.dish_group = "unknown_mixed_entree"
        result.confidence = "low"

    _save_mapping(
        client,
        dish_name=dish_name,
        dish_group=result.dish_group,
        confidence=result.confidence,
        source="llm",
    )
    return {
        "dish_group": result.dish_group,
        "confidence": result.confidence,
        "source": "llm",
    }
