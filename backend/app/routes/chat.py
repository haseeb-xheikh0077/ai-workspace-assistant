import json
import logging
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.models.chat import ChatRequest, ChatResponse
from app.services.llm import LLMService, LLMServiceError
from app.services.session_store import append_message, get_history

logger = logging.getLogger(__name__)
router = APIRouter()

_llm_service: LLMService | None = None


def get_llm_service() -> LLMService:
    """Create LLM client on first use so /health works without an API key."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service


def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Non-streaming chat (fallback). Prefer /api/chat/stream for the UI."""
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    if request.use_rag:
        raise HTTPException(
            status_code=501,
            detail="RAG is not enabled yet. Coming in Week 3.",
        )

    session_id = request.session_id or str(uuid.uuid4())
    history = get_history(session_id)

    try:
        reply, tokens_used = await get_llm_service().generate_response(
            message=request.message,
            history=history,
        )
    except LLMServiceError as e:
        logger.warning("Chat failed session=%s: %s", session_id, e.message)
        raise HTTPException(status_code=e.status_code, detail=e.message) from e
    except Exception as e:
        logger.exception("Unexpected chat error session=%s", session_id)
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {type(e).__name__}: {e}",
        ) from e

    append_message(session_id, "user", request.message)
    append_message(session_id, "assistant", reply)
    logger.info("Chat ok session=%s tokens=%s", session_id, tokens_used)

    return ChatResponse(
        session_id=session_id,
        message=reply,
        tokens_used=tokens_used,
    )


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    """Stream assistant reply as Server-Sent Events (SSE)."""
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    if request.use_rag:
        raise HTTPException(
            status_code=501,
            detail="RAG is not enabled yet. Coming in Week 3.",
        )

    session_id = request.session_id or str(uuid.uuid4())
    history = get_history(session_id)
    user_message = request.message

    async def event_generator():
        append_message(session_id, "user", user_message)
        yield _sse({"type": "session", "session_id": session_id})

        parts: list[str] = []
        tokens_used = 0

        try:
            async for token, usage_hint in get_llm_service().stream_response(
                message=user_message,
                history=history,
            ):
                if token:
                    parts.append(token)
                    yield _sse({"type": "token", "content": token})
                elif not token and usage_hint is not None:
                    tokens_used = usage_hint

            reply = "".join(parts)
            append_message(session_id, "assistant", reply)
            logger.info("Stream ok session=%s tokens=%s", session_id, tokens_used)
            yield _sse({"type": "done", "tokens_used": tokens_used})

        except LLMServiceError as e:
            logger.warning("Stream failed session=%s: %s", session_id, e.message)
            yield _sse({"type": "error", "message": e.message, "status": e.status_code})
        except Exception as e:
            logger.exception("Unexpected stream error session=%s", session_id)
            yield _sse(
                {
                    "type": "error",
                    "message": f"Unexpected error: {type(e).__name__}: {e}",
                    "status": 500,
                }
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
