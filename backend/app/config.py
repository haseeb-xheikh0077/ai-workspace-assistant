from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_SYSTEM_PROMPT = """You are AI Workspace Assistant, a professional work-focused helper.

Rules:
- Be clear, concise, and actionable.
- If you are unsure, say so instead of guessing.
- Use bullet points for lists when helpful.
- Keep answers focused on work: documents, tasks, planning, and communication.
"""


class Settings(BaseSettings):
    APP_NAME: str = "AI Workspace Assistant"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_TIMEOUT_SECONDS: float = 60.0
    OPENAI_MAX_TOKENS: int = Field(default=2000, ge=1, le=16000)
    OPENAI_TEMPERATURE: float = Field(default=0.7, ge=0.0, le=2.0)
    SYSTEM_PROMPT: str = DEFAULT_SYSTEM_PROMPT

    DATABASE_URL: str = "sqlite:///./app.db"
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    USE_POSTGRES_VECTOR: bool = False
    EMBEDDING_DIMENSION: int = 1536

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
