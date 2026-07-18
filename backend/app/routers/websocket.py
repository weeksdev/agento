"""WebSocket endpoint for real-time chat."""
from uuid import UUID
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.websocket_manager import manager
from app.services.conversation_service import ConversationService

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{conversation_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    conversation_id: UUID,
):
    """
    WebSocket endpoint for real-time chat updates.
    Clients connect to a specific conversation and receive real-time updates.
    """
    # Accept connection
    await manager.connect(websocket, conversation_id)
    
    try:
        # Keep connection alive and listen for messages
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            
            # Echo back for now - actual message handling is done via REST API
            # This is mainly for receiving real-time updates
            # You could extend this to handle direct message sending via WebSocket
            
            # Send acknowledgment
            await websocket.send_json({
                "type": "ack",
                "status": "received"
            })
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, conversation_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket, conversation_id)



