"""Agent management endpoints."""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app import schemas
from app.database import get_db
from app.services.agent_service import AgentService
from app.services.conversation_service import ConversationService
from app.llm.client import llm_client

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.post("", response_model=schemas.AgentResponse, status_code=status.HTTP_201_CREATED)
def create_agent(
    agent: schemas.AgentCreate,
    db: Session = Depends(get_db)
):
    """Create a new agent."""
    return AgentService.create_agent(db, agent)


@router.get("", response_model=List[schemas.AgentResponse])
def list_agents(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List all agents."""
    return AgentService.get_agents(db, limit=limit, offset=offset)


@router.get("/{agent_id}", response_model=schemas.AgentResponse)
def get_agent(
    agent_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific agent."""
    agent = AgentService.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    return agent


@router.post("/message", response_model=schemas.AgentMessageResponse)
async def agent_to_agent_message(
    request: schemas.AgentMessageRequest,
    db: Session = Depends(get_db)
):
    """
    Agent-to-agent communication endpoint.
    Allows one agent to send a message to another agent.
    """
    # Verify both agents exist
    from_agent = AgentService.get_agent(db, request.from_agent_id)
    to_agent = AgentService.get_agent(db, request.to_agent_id)
    
    if not from_agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="From agent not found"
        )
    
    if not to_agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="To agent not found"
        )
    
    # Create or find conversation between agents
    # For simplicity, create a new conversation each time
    # In production, you might want to reuse existing conversations
    conversation = ConversationService.create_conversation(
        db,
        schemas.ConversationCreate(
            title=f"{from_agent.name} → {to_agent.name}",
            conversation_type="agent_agent",
            participants=[
                schemas.ParticipantInfo(type="agent", id=from_agent.id),
                schemas.ParticipantInfo(type="agent", id=to_agent.id)
            ]
        )
    )
    
    # Add from_agent's message
    ConversationService.add_message(
        db,
        schemas.MessageCreate(
            conversation_id=conversation.id,
            sender_type="agent",
            sender_id=from_agent.id,
            content=request.message,
            role="user"
        )
    )
    
    # Get response from to_agent
    messages = [{"role": "user", "content": request.message}]
    
    if to_agent.system_prompt:
        messages.insert(0, {"role": "system", "content": to_agent.system_prompt})
    
    try:
        response = await llm_client.chat(
            messages=messages,
            model=to_agent.model,
            stream=False,
            temperature=0.7
        )
        
        response_content = response.choices[0].message.content
        
        # Save to_agent's response
        ConversationService.add_message(
            db,
            schemas.MessageCreate(
                conversation_id=conversation.id,
                sender_type="agent",
                sender_id=to_agent.id,
                content=response_content,
                role="assistant"
            )
        )
        
        return schemas.AgentMessageResponse(
            conversation_id=conversation.id,
            response=response_content,
            extra_data=request.context
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting agent response: {str(e)}"
        )

