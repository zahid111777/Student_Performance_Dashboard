import os
from dotenv import load_dotenv

load_dotenv()


def call_gemini(prompt: str, api_key: str = None, model: str = None) -> dict:
    try:
        import google.generativeai as genai
    except ImportError:
        raise ValueError("google-generativeai package not installed")

    key = api_key or os.getenv("GEMINI_API_KEY")
    mdl = model or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    if not key:
        raise ValueError("Gemini API key not configured")

    genai.configure(api_key=key)
    gen_model = genai.GenerativeModel(mdl)
    response = gen_model.generate_content(prompt)
    return {
        "content": response.text,
        "provider_used": "gemini",
        "model_used": mdl,
    }
