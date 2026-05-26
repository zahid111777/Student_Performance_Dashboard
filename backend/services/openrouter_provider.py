import requests
import os
from dotenv import load_dotenv

load_dotenv()


def call_openrouter(prompt: str, api_key: str = None, model: str = None) -> dict:
    key = api_key or os.getenv("OPENROUTER_API_KEY")
    mdl = model or os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3-70b-instruct:free")
    if not key:
        raise ValueError("OpenRouter API key not configured")

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "Student Performance Dashboard",
        },
        json={
            "model": mdl,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 1024,
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return {
        "content": data["choices"][0]["message"]["content"],
        "provider_used": "openrouter",
        "model_used": mdl,
    }
