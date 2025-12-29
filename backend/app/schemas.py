"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr


# ============= User Schemas =============

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============= Agent Schemas =============

class AgentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., description="e.g., 'ollama/llama2', 'gpt-4'")
    system_prompt: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class AgentCreate(AgentBase):
    pass


class AgentResponse(AgentBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============= Message Schemas =============

class MessageBase(BaseModel):
    content: str
    role: str = Field(..., pattern="^(user|assistant|system|function|tool)$")
    extra_data: Optional[Dict[str, Any]] = None


class MessageCreate(BaseModel):
    conversation_id: UUID
    sender_type: str = Field(..., pattern="^(user|agent|system)$")
    sender_id: Optional[UUID] = None
    content: str
    role: str = "user"
    extra_data: Optional[Dict[str, Any]] = None


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    sender_type: str
    sender_id: Optional[UUID]
    role: str
    content: str
    extra_data: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Conversation Schemas =============

class ParticipantInfo(BaseModel):
    type: str = Field(..., pattern="^(user|agent)$")
    id: UUID


class ConversationBase(BaseModel):
    title: Optional[str] = None
    conversation_type: str = Field(default="human_agent", pattern="^(human_agent|agent_agent|multi_party|team_chat)$")
    system_prompt: Optional[str] = None


class ConversationCreate(ConversationBase):
    participants: List[ParticipantInfo] = Field(..., min_length=2)


class ConversationResponse(ConversationBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ConversationWithParticipants(ConversationResponse):
    participants: List[Dict[str, Any]]
    last_message: Optional[MessageResponse] = None


# ============= WebSocket Schemas =============

class WSMessage(BaseModel):
    type: str = Field(..., pattern="^(message|typing|stream)$")
    content: Optional[str] = None
    sender_type: Optional[str] = None
    sender_id: Optional[UUID] = None


class WSMessageOut(BaseModel):
    type: str
    message_id: Optional[UUID] = None
    sender_type: Optional[str] = None
    sender_id: Optional[UUID] = None
    sender_name: Optional[str] = None
    content: Optional[str] = None
    created_at: Optional[datetime] = None
    is_complete: Optional[bool] = None
    token: Optional[str] = None


# ============= Agent Communication Schemas =============

class AgentMessageRequest(BaseModel):
    from_agent_id: UUID
    to_agent_id: UUID
    message: str
    context: Optional[Dict[str, Any]] = None


class AgentMessageResponse(BaseModel):
    conversation_id: UUID
    response: str
    extra_data: Optional[Dict[str, Any]] = None


# ============= Chat Request/Response =============

class ChatRequest(BaseModel):
    conversation_id: UUID
    content: str
    sender_type: str = "user"
    sender_id: UUID
    stream: bool = False


class ChatResponse(BaseModel):
    message: MessageResponse
    ai_response: Optional[MessageResponse] = None


# ============= Team Chat Schemas =============

class TeamChatCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    agent_ids: List[UUID] = Field(..., min_length=1, description="List of agent IDs to add to the team")
    user_id: UUID


class TeamChatMessageRequest(BaseModel):
    content: str
    user_id: UUID


class TeamChatResponse(BaseModel):
    conversation: ConversationResponse
    participants: List[Dict[str, Any]]
    user_message: MessageResponse
    agent_responses: List[MessageResponse]


# ============= Tool Execution Schemas =============

class ToolExecutionCreate(BaseModel):
    agent_id: UUID
    conversation_id: Optional[UUID] = None
    tool_name: str
    toolset_name: Optional[str] = None
    arguments: Dict[str, Any]


class ToolExecutionResponse(BaseModel):
    id: UUID
    agent_id: UUID
    conversation_id: Optional[UUID]
    tool_name: str
    toolset_name: Optional[str]
    arguments: Dict[str, Any]
    result: Optional[Dict[str, Any]]
    status: str
    error_message: Optional[str]
    execution_time_ms: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Agent Memory Schemas =============

class AgentMemoryCreate(BaseModel):
    content: str
    tags: Optional[List[str]] = None
    importance: int = Field(default=5, ge=1, le=10)


class AgentMemoryResponse(BaseModel):
    id: UUID
    agent_id: UUID
    content: str
    tags: Optional[List[str]]
    importance: int
    accessed_count: int
    last_accessed: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AgentMemorySearch(BaseModel):
    query: Optional[str] = None
    tags: Optional[List[str]] = None
    min_importance: Optional[int] = Field(None, ge=1, le=10)
    limit: int = Field(default=10, ge=1, le=100)


# ============= Tool Configuration Schemas =============

class ToolsetInfo(BaseModel):
    name: str
    description: str
    tool_count: int
    tools: List[Dict[str, Any]]


class AgentToolConfig(BaseModel):
    enabled_toolsets: List[str] = Field(default_factory=list)
    tool_permissions: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    requires_approval: List[str] = Field(default_factory=list)
    max_tool_calls_per_message: int = Field(default=10, ge=1, le=50)


class AgentToolConfigUpdate(BaseModel):
    enabled_toolsets: Optional[List[str]] = None
    tool_permissions: Optional[Dict[str, Dict[str, Any]]] = None
    requires_approval: Optional[List[str]] = None
    max_tool_calls_per_message: Optional[int] = Field(None, ge=1, le=50)

