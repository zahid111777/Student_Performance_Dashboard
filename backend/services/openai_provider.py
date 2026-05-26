import requests
import os
from dotenv import load_dotenv

load_dotenv()


def call_openai(prompt: str, api_key: str = None, model: str = None) -> dict:
    key = api_key or os.getenv("OPENAI_API_KEY")
    mdl = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not key:
        raise ValueError("OpenAI API key not configured")

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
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
        "provider_used": "openai",
        "model_used": mdl,
    }
