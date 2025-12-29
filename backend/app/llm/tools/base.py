"""Base classes for tool system."""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from uuid import UUID


class BaseTool(ABC):
    """Base class for all tools."""
    
    def __init__(self):
        """Initialize base tool."""
        self.name: str = ""
        self.description: str = ""
        self.parameters: Dict[str, Any] = {}
        self.requires_approval: bool = False
        self.security_level: str = "safe"  # safe, restricted, dangerous
        
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """
        Execute the tool.
        
        Args:
            **kwargs: Tool-specific arguments
            
        Returns:
            Tool execution result
        """
        pass
    
    def to_openai_format(self) -> Dict[str, Any]:
        """
        Convert tool to OpenAI function calling format.
        
        Returns:
            Tool definition in OpenAI format
        """
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """
        Validate if tool execution is allowed.
        
        Args:
            agent_config: Agent configuration with tool permissions
            arguments: Tool arguments to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Default implementation - can be overridden by specific tools
        return True, None
    
    def get_toolset_name(self) -> str:
        """
        Get the name of the toolset this tool belongs to.
        
        Returns:
            Toolset name (e.g., "filesystem_tools")
        """
        # Default: derive from class module
        module_parts = self.__class__.__module__.split('.')
        if len(module_parts) > 0:
            return module_parts[-1]  # e.g., "filesystem_tools"
        return "unknown"


class BaseToolset:
    """Base class for grouping related tools."""
    
    def __init__(self):
        """Initialize toolset."""
        self.name: str = ""
        self.description: str = ""
        self.tools: List[BaseTool] = []
        
    def get_tools(self) -> List[BaseTool]:
        """
        Get all tools in this toolset.
        
        Returns:
            List of tools
        """
        return self.tools
    
    def get_tool(self, tool_name: str) -> Optional[BaseTool]:
        """
        Get a specific tool by name.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Tool instance or None
        """
        for tool in self.tools:
            if tool.name == tool_name:
                return tool
        return None
    
    def to_openai_format(self) -> List[Dict[str, Any]]:
        """
        Convert all tools to OpenAI format.
        
        Returns:
            List of tool definitions
        """
        return [tool.to_openai_format() for tool in self.tools]

