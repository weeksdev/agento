"""Tool management API endpoints."""
from typing import List
from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Agent, ToolExecution, AgentMemory
from app.schemas import (
    ToolsetInfo,
    AgentToolConfigUpdate,
    ToolExecutionResponse,
    AgentMemoryCreate,
    AgentMemoryResponse,
    AgentMemorySearch
)
from app.llm.tools import tool_registry

router = APIRouter(prefix="/api/tools", tags=["tools"])


@router.get("/available", response_model=List[ToolsetInfo])
async def get_available_toolsets():
    """
    Get all available toolsets and their tools.
    
    Returns:
        List of toolset information
    """
    toolsets = tool_registry.list_available_toolsets()
    return toolsets


@router.get("/agents/{agent_id}/config")
async def get_agent_tool_config(
    agent_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get tool configuration for a specific agent.
    
    Args:
        agent_id: Agent ID
        db: Database session
        
    Returns:
        Agent tool configuration
    """
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    config = agent.config or {}
    tool_config = {
        "enabled_toolsets": config.get("enabled_toolsets", []),
        "tool_permissions": config.get("tool_permissions", {}),
        "requires_approval": config.get("requires_approval", []),
        "max_tool_calls_per_message": config.get("max_tool_calls_per_message", 10)
    }
    
    return tool_config


@router.put("/agents/{agent_id}/config")
async def update_agent_tool_config(
    agent_id: UUID,
    config_update: AgentToolConfigUpdate,
    db: Session = Depends(get_db)
):
    """
    Update tool configuration for an agent.
    
    Args:
        agent_id: Agent ID
        config_update: Tool configuration updates
        db: Database session
        
    Returns:
        Updated configuration
    """
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get current config or initialize
    config = agent.config or {}
    
    # Update fields if provided
    if config_update.enabled_toolsets is not None:
        config["enabled_toolsets"] = config_update.enabled_toolsets
    
    if config_update.tool_permissions is not None:
        if "tool_permissions" not in config:
            config["tool_permissions"] = {}
        config["tool_permissions"].update(config_update.tool_permissions)
    
    if config_update.requires_approval is not None:
        config["requires_approval"] = config_update.requires_approval
    
    if config_update.max_tool_calls_per_message is not None:
        config["max_tool_calls_per_message"] = config_update.max_tool_calls_per_message
    
    # Save updated config
    agent.config = config
    db.commit()
    db.refresh(agent)
    
    return {
        "enabled_toolsets": config.get("enabled_toolsets", []),
        "tool_permissions": config.get("tool_permissions", {}),
        "requires_approval": config.get("requires_approval", []),
        "max_tool_calls_per_message": config.get("max_tool_calls_per_message", 10)
    }


@router.get("/agents/{agent_id}/tools")
async def get_agent_tools(
    agent_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get available tools for a specific agent based on configuration.
    
    Args:
        agent_id: Agent ID
        db: Database session
        
    Returns:
        List of available tools in OpenAI format
    """
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    tools = tool_registry.get_tools_for_agent(agent.config)
    
    return {
        "agent_id": agent_id,
        "agent_name": agent.name,
        "tools": tools,
        "tool_count": len(tools)
    }


@router.get("/executions", response_model=List[ToolExecutionResponse])
async def get_tool_executions(
    agent_id: UUID = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get tool execution history.
    
    Args:
        agent_id: Filter by agent ID (optional)
        limit: Maximum number of results
        db: Database session
        
    Returns:
        List of tool executions
    """
    query = db.query(ToolExecution)
    
    if agent_id:
        query = query.filter(ToolExecution.agent_id == agent_id)
    
    executions = query.order_by(ToolExecution.created_at.desc()).limit(limit).all()
    
    return executions


@router.get("/executions/{execution_id}", response_model=ToolExecutionResponse)
async def get_tool_execution(
    execution_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get a specific tool execution.
    
    Args:
        execution_id: Tool execution ID
        db: Database session
        
    Returns:
        Tool execution details
    """
    execution = db.query(ToolExecution).filter(ToolExecution.id == execution_id).first()
    
    if not execution:
        raise HTTPException(status_code=404, detail="Tool execution not found")
    
    return execution


# ============= Memory Endpoints =============

@router.post("/agents/{agent_id}/memory", response_model=AgentMemoryResponse)
async def create_agent_memory(
    agent_id: UUID,
    memory: AgentMemoryCreate,
    db: Session = Depends(get_db)
):
    """
    Store a memory for an agent.
    
    Args:
        agent_id: Agent ID
        memory: Memory data
        db: Database session
        
    Returns:
        Created memory
    """
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Create memory
    db_memory = AgentMemory(
        agent_id=agent_id,
        content=memory.content,
        tags=memory.tags,
        importance=memory.importance
    )
    
    db.add(db_memory)
    db.commit()
    db.refresh(db_memory)
    
    return db_memory


@router.get("/agents/{agent_id}/memory", response_model=List[AgentMemoryResponse])
async def list_agent_memories(
    agent_id: UUID,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    List memories for an agent.
    
    Args:
        agent_id: Agent ID
        limit: Maximum number of results
        db: Database session
        
    Returns:
        List of memories
    """
    memories = db.query(AgentMemory).filter(
        AgentMemory.agent_id == agent_id
    ).order_by(
        AgentMemory.created_at.desc()
    ).limit(limit).all()
    
    return memories


@router.post("/agents/{agent_id}/memory/search", response_model=List[AgentMemoryResponse])
async def search_agent_memories(
    agent_id: UUID,
    search: AgentMemorySearch,
    db: Session = Depends(get_db)
):
    """
    Search agent memories.
    
    Args:
        agent_id: Agent ID
        search: Search parameters
        db: Database session
        
    Returns:
        Matching memories
    """
    query = db.query(AgentMemory).filter(AgentMemory.agent_id == agent_id)
    
    # Apply filters
    if search.query:
        query = query.filter(AgentMemory.content.ilike(f"%{search.query}%"))
    
    if search.min_importance:
        query = query.filter(AgentMemory.importance >= search.min_importance)
    
    # Note: Tag filtering would require JSON operations specific to the database
    # For PostgreSQL, you could use: AgentMemory.tags.contains(search.tags)
    
    memories = query.order_by(
        AgentMemory.importance.desc(),
        AgentMemory.created_at.desc()
    ).limit(search.limit).all()
    
    return memories


@router.delete("/agents/{agent_id}/memory/{memory_id}")
async def delete_agent_memory(
    agent_id: UUID,
    memory_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Delete an agent memory.
    
    Args:
        agent_id: Agent ID
        memory_id: Memory ID
        db: Database session
        
    Returns:
        Success message
    """
    memory = db.query(AgentMemory).filter(
        AgentMemory.id == memory_id,
        AgentMemory.agent_id == agent_id
    ).first()
    
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")
    
    db.delete(memory)
    db.commit()
    
    return {"message": "Memory deleted successfully"}

