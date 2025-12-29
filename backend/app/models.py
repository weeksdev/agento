"""Database models."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, CheckConstraint, Index, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    """User model."""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Agent(Base):
    """Agent model."""
    __tablename__ = "agents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)  # e.g., "ollama/llama2", "gpt-4"
    system_prompt = Column(Text, nullable=True)
    api_key = Column(String(255), nullable=True, unique=True)  # For agent authentication
    config = Column(JSON, nullable=True)  # Additional configuration
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Conversation(Base):
    """Conversation model."""
    __tablename__ = "conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=True)
    conversation_type = Column(
        String(20), 
        nullable=False,
        default="human_agent"
    )
    system_prompt = Column(Text, nullable=True)  # Custom system prompt for this conversation
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        CheckConstraint(
            "conversation_type IN ('human_agent', 'agent_agent', 'multi_party', 'team_chat')",
            name="check_conversation_type"
        ),
    )
    
    # Relationships
    participants = relationship("Participant", back_populates="conversation", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class Participant(Base):
    """Participant model - links users/agents to conversations."""
    __tablename__ = "participants"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    participant_type = Column(String(10), nullable=False)  # 'user' or 'agent'
    participant_id = Column(UUID(as_uuid=True), nullable=False)  # References users.id or agents.id
    joined_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        CheckConstraint(
            "participant_type IN ('user', 'agent')",
            name="check_participant_type"
        ),
        Index("idx_participant_conversation", "conversation_id", "participant_type", "participant_id"),
    )
    
    # Relationships
    conversation = relationship("Conversation", back_populates="participants")


class Message(Base):
    """Message model."""
    __tablename__ = "messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    sender_type = Column(String(10), nullable=False)  # 'user', 'agent', 'system'
    sender_id = Column(UUID(as_uuid=True), nullable=True)  # References users.id or agents.id
    role = Column(String(20), nullable=False)  # 'user', 'assistant', 'system', 'function'
    content = Column(Text, nullable=False)
    extra_data = Column(JSON, nullable=True)  # For tool calls, function results, tokens, etc.
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        CheckConstraint(
            "sender_type IN ('user', 'agent', 'system')",
            name="check_sender_type"
        ),
        CheckConstraint(
            "role IN ('user', 'assistant', 'system', 'function', 'tool')",
            name="check_role"
        ),
        Index("idx_conversation_created", "conversation_id", "created_at"),
    )
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")


class ToolExecution(Base):
    """Tool execution log model."""
    __tablename__ = "tool_executions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=True)
    tool_name = Column(String(100), nullable=False)
    toolset_name = Column(String(100), nullable=True)
    arguments = Column(JSON, nullable=False)
    result = Column(JSON, nullable=True)
    status = Column(String(20), nullable=False)  # 'success', 'error', 'pending_approval'
    error_message = Column(Text, nullable=True)
    execution_time_ms = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    __table_args__ = (
        CheckConstraint(
            "status IN ('success', 'error', 'pending_approval')",
            name="check_tool_execution_status"
        ),
        Index("idx_agent_tool_created", "agent_id", "tool_name", "created_at"),
    )


class AgentMemory(Base):
    """Agent memory storage model."""
    __tablename__ = "agent_memories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    tags = Column(JSON, nullable=True)  # Array of tags
    importance = Column(String(10), default=5, nullable=False)  # 1-10 scale
    accessed_count = Column(String(10), default=0, nullable=False)
    last_accessed = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        Index("idx_agent_memory_created", "agent_id", "created_at"),
        Index("idx_agent_memory_importance", "agent_id", "importance"),
    )

