import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import chat, config_route, health
from app.utils.logger import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="AI Workspace Assistant API",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(config_route.router, prefix="/api", tags=["config"])
app.include_router(chat.router, prefix="/api", tags=["chat"])


@app.on_event("startup")
async def startup() -> None:
    key_ok = bool(
        settings.OPENAI_API_KEY and not settings.OPENAI_API_KEY.startswith("your-")
    )
    logger.info("Starting %s", settings.APP_NAME)
    logger.info("Model: %s | API key configured: %s", settings.OPENAI_MODEL, key_ok)
    logger.info("CORS origins: %s", settings.CORS_ORIGINS)
    if not key_ok:
        logger.warning(
            "OPENAI_API_KEY missing — /api/health works but /api/chat will fail"
        )


@app.get("/")
def home() -> dict:
    return {"message": "Backend Running", "version": "0.2.0"}
