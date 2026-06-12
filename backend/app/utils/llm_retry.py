import re
import time
from collections.abc import Callable
from typing import TypeVar

from app.logging_config import get_logger

logger = get_logger("llm")

T = TypeVar("T")

_RATE_LIMIT_MARKERS = (
    "429",
    "RESOURCE_EXHAUSTED",
    "quota",
    "rate limit",
    "rate_limit",
    "insufficient_quota",
)


def is_rate_limit_error(exc: BaseException) -> bool:
    msg = str(exc).lower()
    return any(marker.lower() in msg for marker in _RATE_LIMIT_MARKERS)


def _parse_retry_seconds(exc: BaseException) -> float:
    match = re.search(r"retry in (\d+(?:\.\d+)?)s", str(exc), re.IGNORECASE)
    if match:
        return float(match.group(1)) + 1.0
    return 5.0


def invoke_with_retry(
    fn: Callable[[], T],
    *,
    max_attempts: int = 3,
    label: str = "OpenAI",
) -> T:
    last_exc: BaseException | None = None
    logger.info("[%s] calling LLM...", label)
    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
            if attempt > 1:
                logger.info("[%s] succeeded on attempt %d/%d", label, attempt, max_attempts)
            else:
                logger.info("[%s] succeeded", label)
            return result
        except Exception as exc:
            last_exc = exc
            if is_rate_limit_error(exc):
                logger.warning(
                    "[%s] rate limit (attempt %d/%d): %s",
                    label,
                    attempt,
                    max_attempts,
                    str(exc)[:200],
                )
            else:
                logger.error("[%s] failed (attempt %d/%d): %s", label, attempt, max_attempts, exc)
            if not is_rate_limit_error(exc) or attempt == max_attempts:
                raise
            wait = _parse_retry_seconds(exc)
            logger.info("[%s] retrying in %.0fs...", label, wait)
            time.sleep(wait)
    raise last_exc  # pragma: no cover


def friendly_llm_error(exc: BaseException) -> str:
    if is_rate_limit_error(exc):
        return (
            "OpenAI API quota/rate limit exceeded. Wait about 1 minute and try again, "
            "or use gpt-4o-mini (OPENAI_VISION_MODEL=gpt-4o-mini in backend/.env). "
            "Upload one page at a time to reduce API calls."
        )
    return str(exc)
