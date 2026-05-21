from pydantic import BaseModel


class PublicConfigResponse(BaseModel):
    app_name: str
    model: str
    max_tokens: int
    temperature: float
    timeout_seconds: float
    api_key_configured: bool
