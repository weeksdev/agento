"""WebSocket connection manager for real-time communication."""
from typing import Dict, Set
from uuid import UUID
from fastapi import WebSocket


class ConnectionManager:
    """Manages WebSocket connections for conversations."""
    
    def __init__(self):
        # conversation_id -> set of websockets
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, conversation_id: UUID):
        """Connect a websocket to a conversation."""
        await websocket.accept()
        conversation_key = str(conversation_id)
        
        if conversation_key not in self.active_connections:
            self.active_connections[conversation_key] = set()
        
        self.active_connections[conversation_key].add(websocket)
        print(f"Client connected to conversation {conversation_id}")
    
    def disconnect(self, websocket: WebSocket, conversation_id: UUID):
        """Disconnect a websocket from a conversation."""
        conversation_key = str(conversation_id)
        
        if conversation_key in self.active_connections:
            self.active_connections[conversation_key].discard(websocket)
            
            # Clean up empty conversation
            if not self.active_connections[conversation_key]:
                del self.active_connections[conversation_key]
        
        print(f"Client disconnected from conversation {conversation_id}")
    
    async def send_to_conversation(self, conversation_id: UUID, message: dict):
        """Send a message to all clients in a conversation."""
        conversation_key = str(conversation_id)
        
        if conversation_key not in self.active_connections:
            return
        
        # Send to all connected clients
        disconnected = set()
        for websocket in self.active_connections[conversation_key]:
            try:
                await websocket.send_json(message)
            except Exception as e:
                print(f"Error sending message: {e}")
                disconnected.add(websocket)
        
        # Clean up disconnected clients
        for websocket in disconnected:
            self.active_connections[conversation_key].discard(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients."""
        for conversation_connections in self.active_connections.values():
            for websocket in conversation_connections:
                try:
                    await websocket.send_json(message)
                except Exception:
                    pass
    
    def get_connection_count(self, conversation_id: UUID) -> int:
        """Get number of active connections for a conversation."""
        conversation_key = str(conversation_id)
        if conversation_key in self.active_connections:
            return len(self.active_connections[conversation_key])
        return 0
    
    async def send_agent_typing(self, conversation_id: UUID, agent_id: UUID, agent_name: str, is_typing: bool = True):
        """Send agent typing indicator to conversation."""
        await self.send_to_conversation(conversation_id, {
            "type": "agent_typing",
            "agent_id": str(agent_id),
            "agent_name": agent_name,
            "is_typing": is_typing
        })
    
    async def send_team_message(self, conversation_id: UUID, message_data: dict):
        """Send a new message to all team chat participants."""
        await self.send_to_conversation(conversation_id, {
            "type": "new_message",
            **message_data
        })


# Global connection manager
manager = ConnectionManager()

