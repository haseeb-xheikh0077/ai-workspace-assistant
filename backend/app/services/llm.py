import logging
from collections.abc import AsyncIterator
from typing import Optional

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
    RateLimitError,
)

from app.config import settings

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    """User-facing LLM error with a clear message."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class LLMService:
    """Service for handling LLM interactions."""

    def __init__(self) -> None:
        if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY.startswith("your-"):
            raise LLMServiceError(
                "OPENAI_API_KEY is missing. Set it in backend/.env",
                status_code=503,
            )
        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            timeout=settings.OPENAI_TIMEOUT_SECONDS,
        )
        self.model = settings.OPENAI_MODEL
        self.system_prompt = settings.SYSTEM_PROMPT.strip()

    def _build_messages(
        self, message: str, history: Optional[list[dict]] = None
    ) -> list[dict]:
        messages: list[dict] = [
            {"role": "system", "content": self.system_prompt},
        ]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": message})
        return messages

    def _map_openai_error(self, e: Exception) -> LLMServiceError:
        if isinstance(e, AuthenticationError):
            return LLMServiceError(
                "Invalid OpenAI API key. Check OPENAI_API_KEY in backend/.env",
                status_code=401,
            )
        if isinstance(e, RateLimitError):
            return LLMServiceError(
                "OpenAI quota exceeded. Add billing or credits at platform.openai.com",
                status_code=429,
            )
        if isinstance(e, APITimeoutError):
            return LLMServiceError(
                f"OpenAI request timed out after {settings.OPENAI_TIMEOUT_SECONDS}s. "
                "Try again or increase OPENAI_TIMEOUT_SECONDS in backend/.env",
                status_code=504,
            )
        if isinstance(e, APIConnectionError):
            return LLMServiceError(
                "Cannot reach OpenAI. Check internet, VPN, or firewall.",
                status_code=502,
            )
        if isinstance(e, APIStatusError) and e.status_code == 404:
            return LLMServiceError(
                f"Model '{self.model}' not found. Set OPENAI_MODEL=gpt-4o-mini in backend/.env",
                status_code=400,
            )
        if isinstance(e, APIStatusError):
            return LLMServiceError(f"OpenAI API error: {e.message}", status_code=502)
        return LLMServiceError(str(e), status_code=502)

    async def generate_response(
        self,
        message: str,
        history: Optional[list[dict]] = None,
    ) -> tuple[str, int]:
        messages = self._build_messages(message, history)

        logger.info(
            "OpenAI request model=%s history_turns=%s",
            self.model,
            len(history) if history else 0,
        )

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE,
            )
        except Exception as e:
            raise self._map_openai_error(e) from e

        content = response.choices[0].message.content or ""
        tokens = response.usage.total_tokens if response.usage else 0
        logger.info("OpenAI response tokens=%s", tokens)
        return content, tokens

    async def stream_response(
        self,
        message: str,
        history: Optional[list[dict]] = None,
    ) -> AsyncIterator[tuple[str, Optional[int]]]:
        """
        Yield (token_text, tokens_used).
        tokens_used is only set on the final yield when OpenAI sends usage.
        """
        messages = self._build_messages(message, history)

        logger.info(
            "OpenAI stream model=%s history_turns=%s",
            self.model,
            len(history) if history else 0,
        )

        try:
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE,
                stream=True,
                stream_options={"include_usage": True},
            )
        except Exception as e:
            raise self._map_openai_error(e) from e

        tokens_used: Optional[int] = None
        async for chunk in stream:
            if chunk.usage:
                tokens_used = chunk.usage.total_tokens

            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta.content
            if delta:
                yield delta, None

        # Final tuple carries token count (text empty)
        yield "", tokens_used if tokens_used is not None else 0
