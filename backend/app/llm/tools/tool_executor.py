"""Tool executor for running tools with proper error handling."""
import time
import logging
from typing import Dict, Any, List, Optional
from uuid import UUID
from .registry import tool_registry
from .tool_security import security_manager

logger = logging.getLogger(__name__)


class ToolExecutor:
    """Handles tool execution with security, logging, and error handling."""
    
    def __init__(self):
        """Initialize tool executor."""
        self.max_iterations = 10  # Prevent infinite loops
    
    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        agent_id: UUID,
        agent_config: Optional[Dict[str, Any]] = None,
        conversation_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """
        Execute a single tool with security checks.
        
        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments
            agent_id: ID of the agent
            agent_config: Agent configuration
            conversation_id: Associated conversation ID
            
        Returns:
            Execution result with status, result/error, and metadata
        """
        start_time = time.time()
        
        try:
            # Get the tool
            tool = tool_registry.get_tool(tool_name)
            if not tool:
                return {
                    "status": "error",
                    "error": f"Tool not found: {tool_name}",
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                }
            
            # If no config provided, create a permissive one for testing
            if not agent_config:
                agent_config = {
                    "enabled_toolsets": [tool.get_toolset_name()],
                    "tool_permissions": {}
                }
            
            # Security checks
            toolset_name = tool.get_toolset_name()
            
            # 1. Check if toolset is enabled
            is_valid, error = security_manager.validate_toolset_enabled(
                toolset_name, agent_config
            )
            if not is_valid:
                return {
                    "status": "error",
                    "error": error,
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                }
            
            # 2. Check rate limits
            is_allowed, error = security_manager.check_rate_limit(
                agent_id, toolset_name, agent_config
            )
            if not is_allowed:
                return {
                    "status": "error",
                    "error": error,
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                }
            
            # 3. Validate arguments
            is_valid, error = security_manager.validate_tool_arguments(
                tool_name, arguments, agent_config
            )
            if not is_valid:
                return {
                    "status": "error",
                    "error": error,
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                }
            
            # 4. Tool-specific permission validation
            is_valid, error = tool.validate_permissions(agent_config, arguments)
            if not is_valid:
                return {
                    "status": "error",
                    "error": error,
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                }
            
            # 5. Check if approval required
            if security_manager.requires_approval(tool_name, agent_config):
                return {
                    "status": "pending_approval",
                    "tool_name": tool_name,
                    "arguments": arguments,
                    "message": "This tool requires approval before execution",
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                }
            
            # Execute the tool
            logger.info(f"Executing tool {tool_name} for agent {agent_id}")
            result = await tool.execute(**arguments)
            
            execution_time = int((time.time() - start_time) * 1000)
            
            return {
                "status": "success",
                "result": result,
                "tool_name": tool_name,
                "execution_time_ms": execution_time
            }
            
        except Exception as e:
            logger.error(f"Tool execution error: {e}", exc_info=True)
            return {
                "status": "error",
                "error": str(e),
                "tool_name": tool_name,
                "execution_time_ms": int((time.time() - start_time) * 1000)
            }
    
    async def execute_tool_calls(
        self,
        tool_calls: List[Dict[str, Any]],
        agent_id: UUID,
        agent_config: Optional[Dict[str, Any]] = None,
        conversation_id: Optional[UUID] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute multiple tool calls.
        
        Args:
            tool_calls: List of tool calls to execute
            agent_id: Agent ID
            agent_config: Agent configuration
            conversation_id: Conversation ID
            
        Returns:
            List of execution results
        """
        results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call.get("function", {}).get("name")
            arguments = tool_call.get("function", {}).get("arguments", {})
            
            if isinstance(arguments, str):
                # Parse JSON string if needed
                import json
                try:
                    arguments = json.loads(arguments)
                except json.JSONDecodeError:
                    arguments = {}
            
            result = await self.execute_tool(
                tool_name=tool_name,
                arguments=arguments,
                agent_id=agent_id,
                agent_config=agent_config,
                conversation_id=conversation_id
            )
            
            results.append({
                "tool_call_id": tool_call.get("id"),
                **result
            })
        
        return results
    
    async def execute_with_retries(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        agent_id: UUID,
        agent_config: Optional[Dict[str, Any]] = None,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Execute tool with automatic retries on failure.
        
        Args:
            tool_name: Tool name
            arguments: Tool arguments
            agent_id: Agent ID
            agent_config: Agent configuration
            max_retries: Maximum retry attempts
            
        Returns:
            Execution result
        """
        last_error = None
        
        for attempt in range(max_retries):
            result = await self.execute_tool(
                tool_name=tool_name,
                arguments=arguments,
                agent_id=agent_id,
                agent_config=agent_config
            )
            
            if result["status"] == "success":
                return result
            
            last_error = result
            logger.warning(f"Tool execution attempt {attempt + 1} failed: {result.get('error')}")
            
            # Don't retry on permission errors
            if "permission" in str(result.get("error", "")).lower():
                break
        
        return last_error or {
            "status": "error",
            "error": "Max retries exceeded"
        }


# Global executor instance
tool_executor = ToolExecutor()

