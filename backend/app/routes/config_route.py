from fastapi import APIRouter

from app.config import settings
from app.models.config import PublicConfigResponse

router = APIRouter()


@router.get("/config", response_model=PublicConfigResponse)
async def public_config() -> PublicConfigResponse:
    """Safe settings for the UI (no secrets)."""
    key = settings.OPENAI_API_KEY
    return PublicConfigResponse(
        app_name=settings.APP_NAME,
        model=settings.OPENAI_MODEL,
        max_tokens=settings.OPENAI_MAX_TOKENS,
        temperature=settings.OPENAI_TEMPERATURE,
        timeout_seconds=settings.OPENAI_TIMEOUT_SECONDS,
        api_key_configured=bool(key and not key.startswith("your-")),
    )
