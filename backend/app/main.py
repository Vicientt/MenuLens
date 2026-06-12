from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.logging_config import get_logger, setup_logging
from app.middleware.request_log import RequestLogMiddleware
from app.routers import health, locations, menus, recommend, restaurants

logger = get_logger("startup")


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    settings = get_settings()
    logger.info("MenuLens API starting")
    logger.info("OpenAI text model: %s", settings.openai_model)
    logger.info("OpenAI vision model: %s", settings.openai_vision_model)
    logger.info("OpenAI API key: %s", "set" if settings.openai_api_key else "MISSING")
    logger.info("Supabase URL: %s", settings.supabase_url or "MISSING")
    logger.info(
        "Supabase service role: %s",
        "set" if settings.supabase_service_role_key else "MISSING",
    )
    logger.info("CORS origins: %s", settings.cors_origin_list)
    logger.info("Storage bucket: %s", settings.menu_storage_bucket)
    yield
    logger.info("MenuLens API shutting down")


app = FastAPI(
    title="MenuLens API",
    description="Eating-out decision engine backend",
    version="0.1.0",
    lifespan=lifespan,
)

settings = get_settings()

app.add_middleware(RequestLogMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(locations.router)
app.include_router(restaurants.router)
app.include_router(menus.router)
app.include_router(recommend.router)
