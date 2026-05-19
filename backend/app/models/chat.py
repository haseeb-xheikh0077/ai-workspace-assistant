from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str = Field(..., min_length=1, max_length=10000)
    use_rag: bool = False


class ChatResponse(BaseModel):
    session_id: str
    message: str
    sources: Optional[list[dict]] = None
    tokens_used: int = 0
