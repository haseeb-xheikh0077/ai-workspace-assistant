import uuid

from fastapi import APIRouter, HTTPException

from app.models.chat import ChatRequest, ChatResponse
from app.services.llm import LLMService, LLMServiceError
from app.services.session_store import append_message, get_history

router = APIRouter()
llm_service = LLMService()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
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
        reply, tokens_used = await llm_service.generate_response(
            message=request.message,
            history=history,
        )
    except LLMServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {type(e).__name__}: {e}",
        ) from e

    append_message(session_id, "user", request.message)
    append_message(session_id, "assistant", reply)

    return ChatResponse(
        session_id=session_id,
        message=reply,
        tokens_used=tokens_used,
    )
