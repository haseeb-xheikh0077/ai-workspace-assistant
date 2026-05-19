from typing import Optional

from openai import APIConnectionError, APIStatusError, AsyncOpenAI, AuthenticationError, RateLimitError

from app.config import settings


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
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    async def generate_response(
        self,
        message: str,
        history: Optional[list[dict]] = None,
    ) -> tuple[str, int]:
        messages: list[dict] = [
            {"role": "system", "content": "You are a helpful AI assistant."},
        ]

        if history:
            messages.extend(history)

        messages.append({"role": "user", "content": message})

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=2000,
                temperature=0.7,
            )
        except AuthenticationError as e:
            raise LLMServiceError(
                "Invalid OpenAI API key. Check OPENAI_API_KEY in backend/.env",
                status_code=401,
            ) from e
        except RateLimitError as e:
            raise LLMServiceError(
                "OpenAI quota exceeded. Add billing or credits at platform.openai.com",
                status_code=429,
            ) from e
        except APIConnectionError as e:
            raise LLMServiceError(
                "Cannot reach OpenAI. Check internet, VPN, or firewall.",
                status_code=502,
            ) from e
        except APIStatusError as e:
            if e.status_code == 404:
                raise LLMServiceError(
                    f"Model '{self.model}' not found. Set OPENAI_MODEL=gpt-4o-mini in backend/.env",
                    status_code=400,
                ) from e
            raise LLMServiceError(
                f"OpenAI API error: {e.message}",
                status_code=502,
            ) from e

        content = response.choices[0].message.content or ""
        tokens = response.usage.total_tokens if response.usage else 0
        return content, tokens
