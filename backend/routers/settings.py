from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.llm import ProviderStatus, ProviderUpdate
from services.auth_service import get_current_user
from services.encryption_service import encrypt_value, decrypt_value
from services.llm_service import test_provider

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("/providers", response_model=ProviderStatus)
def get_provider_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    import os
    return ProviderStatus(
        groq=bool(os.getenv("GROQ_API_KEY") or current_user.encrypted_groq_key),
        openrouter=bool(os.getenv("OPENROUTER_API_KEY") or current_user.encrypted_openrouter_key),
        openai=bool(os.getenv("OPENAI_API_KEY") or current_user.encrypted_openai_key),
        gemini=bool(os.getenv("GEMINI_API_KEY") or current_user.encrypted_gemini_key),
    )


@router.put("/providers")
def update_providers(
    data: ProviderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if data.preferred_provider:
        current_user.preferred_provider = data.preferred_provider
    if data.groq_api_key:
        current_user.encrypted_groq_key = encrypt_value(data.groq_api_key)
    if data.openrouter_api_key:
        current_user.encrypted_openrouter_key = encrypt_value(data.openrouter_api_key)
    if data.openai_api_key:
        current_user.encrypted_openai_key = encrypt_value(data.openai_api_key)
    if data.gemini_api_key:
        current_user.encrypted_gemini_key = encrypt_value(data.gemini_api_key)
    db.commit()
    return {"message": "Provider settings updated"}


@router.post("/providers/test")
def test_provider_endpoint(
    provider: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return test_provider(provider)
