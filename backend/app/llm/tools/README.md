# Tools System

This directory contains the complete toolset system for agent actions.

## Structure

```
tools/
├── __init__.py              # Auto-registration and exports
├── base.py                  # BaseTool and BaseToolset classes
├── registry.py              # ToolRegistry singleton
├── tool_security.py         # ToolSecurityManager
├── tool_executor.py         # ToolExecutor
├── time_tools.py            # Time operations (4 tools)
├── filesystem_tools.py      # File operations (7 tools)
├── web_tools.py             # Web/HTTP operations (4 tools)
├── data_tools.py            # Data processing (4 tools)
├── system_tools.py          # System utilities (3 tools)
└── memory_tools.py          # Agent memory (4 tools)
```

## Quick Usage

```python
from app.llm.tools import tool_registry, tool_executor

# Get tools for an agent
tools = tool_registry.get_tools_for_agent(agent_config)

# Execute a tool
result = await tool_executor.execute_tool(
    tool_name="get_current_time",
    arguments={},
    agent_id=agent_id,
    agent_config=agent_config
)
```

## Available Toolsets

- **time_tools**: Date and time operations
- **filesystem_tools**: File system operations
- **web_tools**: Web scraping and HTTP requests
- **data_tools**: Data parsing and conversion
- **system_tools**: System information and utilities
- **memory_tools**: Agent memory storage

## Documentation

See `documentation/TOOLSET_USAGE_GUIDE.md` for complete documentation.

## Adding Custom Tools

1. Create a new tool class extending `BaseTool`
2. Implement the `execute()` method
3. Create a toolset class extending `BaseToolset`
4. Register in `__init__.py`

Example:

```python
from .base import BaseTool, BaseToolset

class MyTool(BaseTool):
    def __init__(self):
        super().__init__()
        self.name = "my_tool"
        self.description = "Does something"
        self.parameters = {
            "type": "object",
            "properties": {
                "param": {"type": "string"}
            },
            "required": ["param"]
        }
    
    async def execute(self, param: str, **kwargs):
        return {"result": f"Processed: {param}"}

class MyToolset(BaseToolset):
    def __init__(self):
        super().__init__()
        self.name = "my_tools"
        self.description = "My custom tools"
        self.tools = [MyTool()]
```

## Security

All tools go through security validation:
- Toolset must be enabled
- Permissions must be granted
- Rate limits enforced
- Arguments validated

See `tool_security.py` for details.

