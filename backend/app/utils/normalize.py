import re
import unicodedata


def normalize_text(value: str) -> str:
    """Lowercase, strip accents/punctuation, collapse whitespace."""
    text = unicodedata.normalize("NFKD", value)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text


def normalize_restaurant_name(name: str) -> str:
    return normalize_text(name)


def normalize_dish_name(name: str) -> str:
    return normalize_text(name)


def normalize_city_name(name: str) -> str:
    return normalize_text(name)
