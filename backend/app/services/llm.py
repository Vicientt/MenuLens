from functools import lru_cache

from langchain_openai import ChatOpenAI

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger("llm")


@lru_cache
def get_text_llm() -> ChatOpenAI:
    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY must be set in environment")
    logger.info("init text LLM → model=%s (OpenAI)", settings.openai_model)
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0,
    )


@lru_cache
def get_vision_llm() -> ChatOpenAI:
    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY must be set in environment")
    logger.info("init vision LLM → model=%s (OpenAI)", settings.openai_vision_model)
    return ChatOpenAI(
        model=settings.openai_vision_model,
        api_key=settings.openai_api_key,
        temperature=0,
    )
