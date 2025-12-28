"""Team chat endpoints with @mention support."""
from typing import List, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import schemas
from app.database import get_db
from app.services.team_chat_service import TeamChatService

router = APIRouter(prefix="/api/team-chat", tags=["team-chat"])


@router.post("", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def create_team_chat(
    request: schemas.TeamChatCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new team chat with multiple agents.
    
    The user can add multiple agents to have a collaborative conversation
    where agents can be mentioned using @agent_name.
    """
    try:
        conversation = TeamChatService.create_team_chat(
            db=db,
            title=request.title,
            user_id=request.user_id,
            agent_ids=request.agent_ids
        )
        
        # Get participants info
        participants = TeamChatService.get_team_participants(db, conversation.id)
        
        return {
            "conversation": {
                "id": str(conversation.id),
                "title": conversation.title,
                "conversation_type": conversation.conversation_type,
                "created_at": conversation.created_at.isoformat()
            },
            "participants": participants
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating team chat: {str(e)}"
        )


@router.post("/{conversation_id}/message")
async def send_team_message(
    conversation_id: UUID,
    request: schemas.TeamChatMessageRequest,
    db: Session = Depends(get_db)
):
    """
    Send a message in a team chat.
    
    Use @agent_name to mention specific agents. Only mentioned agents will respond.
    Examples:
    - "@CodeLlama help me with this function"
    - "@CodeLlama @DeepSeek what do you both think?"
    - "Just sharing an update" (no mentions = no agent responses)
    """
    try:
        result = await TeamChatService.process_team_message(
            db=db,
            conversation_id=conversation_id,
            user_message=request.content,
            user_id=request.user_id
        )
        
        return {
            "user_message": {
                "id": str(result["user_message"].id),
                "content": result["user_message"].content,
                "created_at": result["user_message"].created_at.isoformat(),
                "sender_type": result["user_message"].sender_type
            },
            "agent_responses": [
                {
                    "id": str(msg.id),
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat(),
                    "sender_id": str(msg.sender_id),
                    "sender_type": msg.sender_type
                }
                for msg in result["agent_responses"]
            ],
            "mentioned_agents": result.get("mentioned_agents", [])
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        print(f"Error processing team message: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing message: {str(e)}"
        )


@router.get("/{conversation_id}/messages")
def get_team_messages(
    conversation_id: UUID,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get message history for a team chat with sender attribution.
    
    Messages include full sender information (username or agent name).
    """
    try:
        messages = TeamChatService.get_team_chat_history(
            db=db,
            conversation_id=conversation_id,
            limit=limit
        )
        
        return {"messages": messages}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching messages: {str(e)}"
        )


@router.get("/{conversation_id}/participants")
def get_team_participants(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get all participants in a team chat.
    
    Returns the user and all agents in the team with their details.
    """
    try:
        participants = TeamChatService.get_team_participants(db, conversation_id)
        return participants
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching participants: {str(e)}"
        )


@router.get("/list")
def list_team_chats(
    user_id: UUID,
    db: Session = Depends(get_db)
):
    """
    List all team chats for a user.
    """
    from app.models import Conversation, Participant
    
    try:
        # Get conversations where user is participant and type is team_chat
        conversations = db.query(Conversation).join(Participant).filter(
            Participant.participant_id == user_id,
            Participant.participant_type == "user",
            Conversation.conversation_type == "team_chat"
        ).order_by(Conversation.updated_at.desc()).all()
        
        result = []
        for conv in conversations:
            participants = TeamChatService.get_team_participants(db, conv.id)
            result.append({
                "id": str(conv.id),
                "title": conv.title,
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat(),
                "participants": participants
            })
        
        return {"team_chats": result}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching team chats: {str(e)}"
        )

