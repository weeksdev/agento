"""Agent memory and knowledge storage tools."""
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4
from datetime import datetime
from .base import BaseTool, BaseToolset


# In-memory storage for now (should be replaced with database)
_agent_memories: Dict[UUID, List[Dict[str, Any]]] = {}


class StoreMemoryTool(BaseTool):
    """Store information in agent memory."""
    
    def __init__(self):
        super().__init__()
        self.name = "store_memory"
        self.description = "Store information in long-term memory"
        self.parameters = {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "Information to remember"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Tags for categorizing this memory (optional)"
                },
                "importance": {
                    "type": "integer",
                    "description": "Importance level 1-10 (optional)",
                    "minimum": 1,
                    "maximum": 10,
                    "default": 5
                }
            },
            "required": ["content"]
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        content: str,
        tags: Optional[List[str]] = None,
        importance: int = 5,
        agent_id: Optional[UUID] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute store memory."""
        if not agent_id:
            return {
                "success": False,
                "error": "Agent ID is required for memory storage"
            }
        
        memory_id = uuid4()
        memory = {
            "id": str(memory_id),
            "content": content,
            "tags": tags or [],
            "importance": importance,
            "created_at": datetime.utcnow().isoformat(),
            "accessed_count": 0,
            "last_accessed": None
        }
        
        if agent_id not in _agent_memories:
            _agent_memories[agent_id] = []
        
        _agent_memories[agent_id].append(memory)
        
        return {
            "success": True,
            "memory_id": str(memory_id),
            "message": "Memory stored successfully"
        }


class RetrieveMemoryTool(BaseTool):
    """Retrieve a specific memory by ID."""
    
    def __init__(self):
        super().__init__()
        self.name = "retrieve_memory"
        self.description = "Retrieve a specific memory by ID"
        self.parameters = {
            "type": "object",
            "properties": {
                "memory_id": {
                    "type": "string",
                    "description": "ID of the memory to retrieve"
                }
            },
            "required": ["memory_id"]
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        memory_id: str,
        agent_id: Optional[UUID] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute retrieve memory."""
        if not agent_id or agent_id not in _agent_memories:
            return {
                "success": False,
                "error": "No memories found for this agent"
            }
        
        for memory in _agent_memories[agent_id]:
            if memory["id"] == memory_id:
                # Update access tracking
                memory["accessed_count"] += 1
                memory["last_accessed"] = datetime.utcnow().isoformat()
                
                return {
                    "success": True,
                    "memory": memory
                }
        
        return {
            "success": False,
            "error": f"Memory not found: {memory_id}"
        }


class SearchMemoryTool(BaseTool):
    """Search through memories."""
    
    def __init__(self):
        super().__init__()
        self.name = "search_memory"
        self.description = "Search through stored memories by keywords or tags"
        self.parameters = {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (searches in content)"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Filter by tags (optional)"
                },
                "min_importance": {
                    "type": "integer",
                    "description": "Minimum importance level (optional)",
                    "minimum": 1,
                    "maximum": 10
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results",
                    "default": 10
                }
            },
            "required": []
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        query: Optional[str] = None,
        tags: Optional[List[str]] = None,
        min_importance: Optional[int] = None,
        limit: int = 10,
        agent_id: Optional[UUID] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute memory search."""
        if not agent_id or agent_id not in _agent_memories:
            return {
                "success": True,
                "memories": [],
                "count": 0
            }
        
        results = []
        
        for memory in _agent_memories[agent_id]:
            # Apply filters
            if min_importance and memory["importance"] < min_importance:
                continue
            
            if tags:
                if not any(tag in memory["tags"] for tag in tags):
                    continue
            
            if query:
                if query.lower() not in memory["content"].lower():
                    continue
            
            results.append(memory)
            
            if len(results) >= limit:
                break
        
        # Sort by importance and recency
        results.sort(
            key=lambda m: (m["importance"], m["created_at"]),
            reverse=True
        )
        
        return {
            "success": True,
            "memories": results,
            "count": len(results)
        }


class ListMemoriesTool(BaseTool):
    """List all memories."""
    
    def __init__(self):
        super().__init__()
        self.name = "list_memories"
        self.description = "List all stored memories"
        self.parameters = {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of memories to return",
                    "default": 20
                },
                "sort_by": {
                    "type": "string",
                    "description": "Sort by field",
                    "enum": ["created_at", "importance", "accessed_count"],
                    "default": "created_at"
                }
            },
            "required": []
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        limit: int = 20,
        sort_by: str = "created_at",
        agent_id: Optional[UUID] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute list memories."""
        if not agent_id or agent_id not in _agent_memories:
            return {
                "success": True,
                "memories": [],
                "count": 0,
                "total_count": 0
            }
        
        memories = _agent_memories[agent_id].copy()
        
        # Sort
        reverse = True
        memories.sort(key=lambda m: m.get(sort_by, 0), reverse=reverse)
        
        # Limit
        limited_memories = memories[:limit]
        
        return {
            "success": True,
            "memories": limited_memories,
            "count": len(limited_memories),
            "total_count": len(memories)
        }


class MemoryToolset(BaseToolset):
    """Toolset for agent memory operations."""
    
    def __init__(self):
        super().__init__()
        self.name = "memory_tools"
        self.description = "Tools for storing and retrieving agent memories"
        self.tools = [
            StoreMemoryTool(),
            RetrieveMemoryTool(),
            SearchMemoryTool(),
            ListMemoriesTool()
        ]

