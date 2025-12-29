"""Tool registry for discovering and managing tools."""
from typing import Dict, List, Any, Optional
from uuid import UUID
from .base import BaseTool, BaseToolset


class ToolRegistry:
    """Registry for managing available tools and toolsets."""
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize registry."""
        if self._initialized:
            return
            
        self.toolsets: Dict[str, BaseToolset] = {}
        self.tools: Dict[str, BaseTool] = {}
        self._initialized = True
    
    def register_toolset(self, toolset: BaseToolset) -> None:
        """
        Register a toolset and its tools.
        
        Args:
            toolset: Toolset to register
        """
        self.toolsets[toolset.name] = toolset
        
        # Register individual tools
        for tool in toolset.get_tools():
            self.tools[tool.name] = tool
    
    def get_toolset(self, name: str) -> Optional[BaseToolset]:
        """
        Get a toolset by name.
        
        Args:
            name: Toolset name
            
        Returns:
            Toolset instance or None
        """
        return self.toolsets.get(name)
    
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """
        Get a tool by name.
        
        Args:
            name: Tool name
            
        Returns:
            Tool instance or None
        """
        return self.tools.get(name)
    
    def get_all_toolsets(self) -> Dict[str, BaseToolset]:
        """
        Get all registered toolsets.
        
        Returns:
            Dictionary of toolset name to toolset instance
        """
        return self.toolsets
    
    def get_all_tools(self) -> Dict[str, BaseTool]:
        """
        Get all registered tools.
        
        Returns:
            Dictionary of tool name to tool instance
        """
        return self.tools
    
    def get_tools_for_agent(
        self,
        agent_config: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Get tools available for an agent based on configuration.
        
        Args:
            agent_config: Agent configuration with enabled_toolsets
            
        Returns:
            List of tool definitions in OpenAI format
        """
        if not agent_config or "enabled_toolsets" not in agent_config:
            # No config means no tools enabled
            return []
        
        enabled_toolsets = agent_config.get("enabled_toolsets", [])
        available_tools = []
        
        for toolset_name in enabled_toolsets:
            toolset = self.get_toolset(toolset_name)
            if toolset:
                available_tools.extend(toolset.to_openai_format())
        
        return available_tools
    
    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        agent_id: Optional[UUID] = None,
        agent_config: Optional[Dict[str, Any]] = None
    ) -> Any:
        """
        Execute a tool by name.
        
        Args:
            tool_name: Name of the tool to execute
            arguments: Arguments to pass to the tool
            agent_id: ID of the agent executing the tool
            agent_config: Agent configuration for permission checks
            
        Returns:
            Tool execution result
            
        Raises:
            ValueError: If tool not found
            PermissionError: If agent doesn't have permission
        """
        tool = self.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool not found: {tool_name}")
        
        # Validate permissions if agent_config provided
        if agent_config:
            is_valid, error_msg = tool.validate_permissions(agent_config, arguments)
            if not is_valid:
                raise PermissionError(f"Permission denied: {error_msg}")
        
        # Execute the tool
        return await tool.execute(**arguments)
    
    def list_available_toolsets(self) -> List[Dict[str, Any]]:
        """
        List all available toolsets with metadata.
        
        Returns:
            List of toolset information
        """
        result = []
        for name, toolset in self.toolsets.items():
            result.append({
                "name": name,
                "description": toolset.description,
                "tool_count": len(toolset.tools),
                "tools": [
                    {
                        "name": tool.name,
                        "description": tool.description,
                        "security_level": tool.security_level,
                        "requires_approval": tool.requires_approval
                    }
                    for tool in toolset.tools
                ]
            })
        return result


# Global registry instance
tool_registry = ToolRegistry()

