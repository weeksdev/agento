"""LLM configuration endpoints."""
from typing import List
from fastapi import APIRouter
from app.llm.client import llm_client

router = APIRouter(prefix="/api/llm", tags=["llm"])


@router.get("/models", response_model=List[str])
def get_available_models():
    """
    Get list of available LLM models.
    
    Returns:
        List of model identifiers that can be used when creating agents or sending messages.
    """
    return llm_client.get_available_models()

