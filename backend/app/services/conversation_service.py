"""Service for conversation operations."""
from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc
from app import models, schemas


class ConversationService:
    """Service for managing conversations."""
    
    @staticmethod
    def create_conversation(
        db: Session,
        conversation_data: schemas.ConversationCreate
    ) -> models.Conversation:
        """Create a new conversation with participants."""
        # Create conversation
        conversation = models.Conversation(
            title=conversation_data.title,
            conversation_type=conversation_data.conversation_type,
            system_prompt=conversation_data.system_prompt
        )
        db.add(conversation)
        db.flush()
        
        # Add participants
        for participant in conversation_data.participants:
            participant_obj = models.Participant(
                conversation_id=conversation.id,
                participant_type=participant.type,
                participant_id=participant.id
            )
            db.add(participant_obj)
        
        db.commit()
        db.refresh(conversation)
        return conversation
    
    @staticmethod
    def get_conversation(db: Session, conversation_id: UUID) -> Optional[models.Conversation]:
        """Get a conversation by ID."""
        return db.query(models.Conversation).filter(
            models.Conversation.id == conversation_id
        ).first()
    
    @staticmethod
    def get_conversations(
        db: Session,
        participant_id: Optional[UUID] = None,
        conversation_type: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[models.Conversation]:
        """Get list of conversations with filters."""
        query = db.query(models.Conversation)
        
        # Filter by participant
        if participant_id:
            query = query.join(models.Participant).filter(
                models.Participant.participant_id == participant_id
            )
        
        # Filter by type
        if conversation_type:
            query = query.filter(models.Conversation.conversation_type == conversation_type)
        
        # Order by most recent
        query = query.order_by(desc(models.Conversation.updated_at))
        
        # Pagination
        query = query.offset(offset).limit(limit)
        
        return query.all()
    
    @staticmethod
    def get_conversation_with_participants(
        db: Session,
        conversation_id: UUID
    ) -> Optional[models.Conversation]:
        """Get conversation with loaded participants."""
        return db.query(models.Conversation).options(
            joinedload(models.Conversation.participants)
        ).filter(
            models.Conversation.id == conversation_id
        ).first()
    
    @staticmethod
    def add_message(
        db: Session,
        message_data: schemas.MessageCreate
    ) -> models.Message:
        """Add a message to a conversation."""
        message = models.Message(
            conversation_id=message_data.conversation_id,
            sender_type=message_data.sender_type,
            sender_id=message_data.sender_id,
            role=message_data.role,
            content=message_data.content,
            extra_data=message_data.extra_data
        )
        db.add(message)
        
        # Update conversation updated_at
        conversation = db.query(models.Conversation).filter(
            models.Conversation.id == message_data.conversation_id
        ).first()
        if conversation:
            from datetime import datetime
            conversation.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(message)
        return message
    
    @staticmethod
    def get_messages(
        db: Session,
        conversation_id: UUID,
        limit: int = 100,
        offset: int = 0
    ) -> List[models.Message]:
        """Get messages for a conversation."""
        return db.query(models.Message).filter(
            models.Message.conversation_id == conversation_id
        ).order_by(models.Message.created_at).offset(offset).limit(limit).all()
    
    @staticmethod
    def get_message_history_for_llm(
        db: Session,
        conversation_id: UUID,
        limit: int = 20
    ) -> List[Dict[str, str]]:
        """Get message history formatted for LLM."""
        messages = db.query(models.Message).filter(
            models.Message.conversation_id == conversation_id
        ).order_by(desc(models.Message.created_at)).limit(limit).all()
        
        # Reverse to chronological order
        messages = list(reversed(messages))
        
        # Format for LLM
        formatted = []
        for msg in messages:
            formatted.append({
                "role": msg.role,
                "content": msg.content
            })
        
        return formatted

