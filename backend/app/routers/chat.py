"""Chat endpoints."""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import schemas, models
from app.database import get_db
from app.services.conversation_service import ConversationService
from app.llm.client import llm_client
from app.services.agent_service import AgentService
from app.websocket_manager import manager

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/message", response_model=schemas.ChatResponse)
async def send_message(
    request: schemas.ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Send a message in a conversation and get AI response.
    """
    # Verify conversation exists
    conversation = ConversationService.get_conversation(db, request.conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    # Save user message
    user_message = ConversationService.add_message(
        db,
        schemas.MessageCreate(
            conversation_id=request.conversation_id,
            sender_type=request.sender_type,
            sender_id=request.sender_id,
            content=request.content,
            role="user"
        )
    )
    
    # Broadcast user message via WebSocket
    await manager.send_to_conversation(
        request.conversation_id,
        {
            "type": "message",
            "message_id": str(user_message.id),
            "sender_type": user_message.sender_type,
            "sender_id": str(user_message.sender_id) if user_message.sender_id else None,
            "content": user_message.content,
            "created_at": user_message.created_at.isoformat(),
            "role": user_message.role
        }
    )
    
    # Get conversation history
    history = ConversationService.get_message_history_for_llm(db, request.conversation_id)
    
    # Get conversation to check for custom system prompt
    conversation = ConversationService.get_conversation(db, request.conversation_id)
    
    # Find agent in conversation to get default system prompt and model
    participants = db.query(models.Participant).filter(
        models.Participant.conversation_id == request.conversation_id,
        models.Participant.participant_type == "agent"
    ).all()
    
    agent = None
    system_prompt = None
    model = None
    
    # Use conversation's custom system prompt if exists, otherwise use agent's default
    if conversation and conversation.system_prompt:
        system_prompt = conversation.system_prompt
    
    if participants:
        from app.services.agent_service import AgentService
        agent = AgentService.get_agent(db, participants[0].participant_id)
        if agent:
            # Use agent's system prompt only if conversation doesn't have a custom one
            if not system_prompt:
                system_prompt = agent.system_prompt
            model = agent.model
    
    # Inject system prompt into message history
    if system_prompt:
        history.insert(0, {
            "role": "system",
            "content": system_prompt
        })
    
    # Send typing indicator
    await manager.send_to_conversation(
        request.conversation_id,
        {
            "type": "typing",
            "sender_type": "agent",
            "is_typing": True
        }
    )
    
    try:
        # Check if agent has tools enabled
        has_tools = agent and agent.config and agent.config.get("enabled_toolsets")
        stream_disabled_notice = None
        if request.stream and has_tools:
            stream_disabled_notice = (
                "Streaming disabled: tools are enabled for this agent."
            )
            await manager.send_to_conversation(
                request.conversation_id,
                {
                    "type": "notice",
                    "notice_type": "streaming_disabled",
                    "content": stream_disabled_notice,
                },
            )
        
        if request.stream and not has_tools:
            # Stream response
            full_response = ""
            async for token in llm_client.stream_chat(
                messages=history,
                model=model,
                temperature=0.7
            ):
                full_response += token
                # Send token via WebSocket
                await manager.send_to_conversation(
                    request.conversation_id,
                    {
                        "type": "stream",
                        "token": token,
                        "is_complete": False
                    }
                )
            
            # Send completion signal
            await manager.send_to_conversation(
                request.conversation_id,
                {
                    "type": "stream",
                    "token": "",
                    "is_complete": True
                }
            )
            
            response_content = full_response
        else:
            # Non-streaming response
            if has_tools:
                # Use chat_with_tools for agents with tools enabled
                result = await llm_client.chat_with_tools(
                    messages=history,
                    agent_id=agent.id,
                    agent_config=agent.config,
                    model=model,
                    temperature=0.7
                )
                response_content = result["content"]
                
                # If there were tool executions, append them to the response
                if result.get("tool_executions"):
                    tool_summary = "\n\n[Tool Executions: " + ", ".join(
                        f"{te['tool_name']}()" for te in result["tool_executions"]
                    ) + "]"
                    response_content += tool_summary
            else:
                # Regular chat without tools
                response = await llm_client.chat(
                    messages=history,
                    model=model,
                    stream=False,
                    temperature=0.7
                )
                response_content = response.choices[0].message.content

        
        # Save AI response
        ai_message = ConversationService.add_message(
            db,
            schemas.MessageCreate(
                conversation_id=request.conversation_id,
                sender_type="agent",
                sender_id=agent.id if agent else None,
                content=response_content,
                role="assistant"
            )
        )
        
        # Broadcast AI message via WebSocket (always, even for streaming)
        await manager.send_to_conversation(
            request.conversation_id,
            {
                "type": "message",
                "message_id": str(ai_message.id),
                "sender_type": "agent",
                "sender_id": str(ai_message.sender_id) if ai_message.sender_id else None,
                "content": ai_message.content,
                "created_at": ai_message.created_at.isoformat(),
                "role": "assistant"
            }
        )
        
        return schemas.ChatResponse(
            message=user_message,
            ai_response=ai_message
        )
        
    except Exception as e:
        print(f"Error getting AI response: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting AI response: {str(e)}"
        )
    finally:
        # Send typing stopped
        await manager.send_to_conversation(
            request.conversation_id,
            {
                "type": "typing",
                "sender_type": "agent",
                "is_typing": False
            }
        )


# Import models for the route above
from app import models
