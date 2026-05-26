from pydantic import BaseModel
from typing import Optional


class LLMRequest(BaseModel):
    prompt: str
    provider: Optional[str] = None  # groq|openrouter|openai|gemini


class LLMResponse(BaseModel):
    content: str
    provider_used: str
    model_used: str


class ProviderStatus(BaseModel):
    groq: bool = False
    openrouter: bool = False
    openai: bool = False
    gemini: bool = False


class ProviderUpdate(BaseModel):
    preferred_provider: Optional[str] = None
    groq_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
