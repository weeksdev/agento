"""Conversation management endpoints."""
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app import schemas
from app.database import get_db
from app.services.conversation_service import ConversationService
from app.services.agent_service import AgentService

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.post("", response_model=schemas.ConversationResponse, status_code=status.HTTP_201_CREATED)
def create_conversation(
    conversation: schemas.ConversationCreate,
    db: Session = Depends(get_db)
):
    """Create a new conversation."""
    return ConversationService.create_conversation(db, conversation)


@router.get("", response_model=List[schemas.ConversationResponse])
def list_conversations(
    participant_id: Optional[UUID] = Query(None),
    conversation_type: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List conversations with optional filters."""
    conversations = ConversationService.get_conversations(
        db,
        participant_id=participant_id,
        conversation_type=conversation_type,
        limit=limit,
        offset=offset
    )
    return conversations


@router.get("/{conversation_id}", response_model=schemas.ConversationResponse)
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific conversation."""
    conversation = ConversationService.get_conversation(db, conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    return conversation


@router.get("/{conversation_id}/messages", response_model=List[schemas.MessageResponse])
def get_conversation_messages(
    conversation_id: UUID,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get messages for a conversation."""
    # Verify conversation exists
    conversation = ConversationService.get_conversation(db, conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    messages = ConversationService.get_messages(
        db,
        conversation_id=conversation_id,
        limit=limit,
        offset=offset
    )
    return messages



