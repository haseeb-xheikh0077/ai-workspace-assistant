import uuid
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str = Field(..., min_length=1, max_length=10000)
    use_rag: bool = False

    @field_validator("message")
    @classmethod
    def message_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Message cannot be empty or whitespace only")
        return stripped

    @field_validator("session_id")
    @classmethod
    def session_id_must_be_uuid(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        stripped = value.strip()
        if not stripped:
            return None
        try:
            uuid.UUID(stripped)
        except ValueError as e:
            raise ValueError("session_id must be a valid UUID") from e
        return stripped


class ChatResponse(BaseModel):
    session_id: str
    message: str
    sources: Optional[list[dict]] = None
    tokens_used: int = 0
