"""Tools system initialization and exports."""
from .base import BaseTool, BaseToolset
from .registry import ToolRegistry, tool_registry
from .tool_security import ToolSecurityManager, security_manager
from .tool_executor import ToolExecutor, tool_executor

# Import all toolsets
from .time_tools import TimeToolset
from .filesystem_tools import FilesystemToolset
from .web_tools import WebToolset
from .data_tools import DataToolset
from .system_tools import SystemToolset
from .memory_tools import MemoryToolset


def initialize_tools():
    """Initialize and register all toolsets."""
    # Register all toolsets
    tool_registry.register_toolset(TimeToolset())
    tool_registry.register_toolset(FilesystemToolset())
    tool_registry.register_toolset(WebToolset())
    tool_registry.register_toolset(DataToolset())
    tool_registry.register_toolset(SystemToolset())
    tool_registry.register_toolset(MemoryToolset())


# Auto-initialize on import
initialize_tools()


# Export main components
__all__ = [
    "BaseTool",
    "BaseToolset",
    "ToolRegistry",
    "tool_registry",
    "ToolSecurityManager",
    "security_manager",
    "ToolExecutor",
    "tool_executor",
    "initialize_tools"
]

