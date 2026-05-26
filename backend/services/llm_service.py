import time
import logging
from typing import Optional
from services.groq_provider import call_groq
from services.openrouter_provider import call_openrouter
from services.openai_provider import call_openai
from services.gemini_provider import call_gemini

logger = logging.getLogger(__name__)

PROVIDER_CHAIN = ["groq", "openrouter", "gemini", "openai"]

PROVIDER_FUNCTIONS = {
    "groq": call_groq,
    "openrouter": call_openrouter,
    "openai": call_openai,
    "gemini": call_gemini,
}


def call_llm(prompt: str, preferred_provider: Optional[str] = None, max_retries: int = 2) -> dict:
    chain = list(PROVIDER_CHAIN)
    if preferred_provider and preferred_provider in chain:
        chain.remove(preferred_provider)
        chain.insert(0, preferred_provider)

    last_error = None
    for provider_name in chain:
        provider_fn = PROVIDER_FUNCTIONS.get(provider_name)
        if not provider_fn:
            continue

        for attempt in range(max_retries):
            try:
                result = provider_fn(prompt)
                return result
            except Exception as e:
                last_error = e
                error_str = str(e)
                logger.warning(f"Provider {provider_name} attempt {attempt + 1} failed: {error_str}")
                if "429" in error_str:
                    time.sleep(2 ** attempt)
                    continue
                break

    raise Exception(f"All LLM providers failed. Last error: {last_error}")


def test_provider(provider_name: str, api_key: Optional[str] = None) -> dict:
    provider_fn = PROVIDER_FUNCTIONS.get(provider_name)
    if not provider_fn:
        return {"success": False, "error": f"Unknown provider: {provider_name}"}

    try:
        kwargs = {"prompt": "Say 'hello' in one word."}
        if api_key:
            kwargs["api_key"] = api_key
        result = provider_fn(**kwargs)
        return {"success": True, "provider": provider_name, "response_preview": result["content"][:50]}
    except Exception as e:
        return {"success": False, "provider": provider_name, "error": str(e)}
