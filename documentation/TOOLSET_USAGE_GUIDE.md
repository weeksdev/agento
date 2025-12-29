# Toolset System Usage Guide

## Overview

The toolset system allows agents to perform actions beyond text generation. Agents can be configured with specific toolsets and permissions to interact with files, web APIs, databases, and more.

---

## Architecture

### Core Components

1. **BaseTool** - Abstract base class for all tools
2. **BaseToolset** - Groups related tools together
3. **ToolRegistry** - Central registry for discovering and accessing tools
4. **ToolSecurityManager** - Validates permissions and enforces security
5. **ToolExecutor** - Executes tools with error handling and logging

### Available Toolsets

| Toolset | Tools | Description |
|---------|-------|-------------|
| `time_tools` | 4 | Date/time operations |
| `filesystem_tools` | 7 | File system operations |
| `web_tools` | 4 | Web scraping and HTTP requests |
| `data_tools` | 4 | Data parsing and conversion |
| `system_tools` | 3 | System information and utilities |
| `memory_tools` | 4 | Agent memory storage |

---

## Configuration

### Agent Tool Configuration

Agents are configured via the `config` JSON field in the database:

```json
{
  "enabled_toolsets": ["filesystem_tools", "web_tools", "time_tools"],
  "tool_permissions": {
    "filesystem_tools": {
      "allowed_paths": ["/workspace", "/tmp"],
      "can_delete": false,
      "can_write": true,
      "max_file_size_mb": 10
    },
    "web_tools": {
      "allowed_domains": ["*.example.com", "api.github.com"],
      "max_requests_per_minute": 30,
      "timeout_seconds": 10
    }
  },
  "requires_approval": ["delete_file", "execute_bash"],
  "max_tool_calls_per_message": 10
}
```

### Configuration Fields

- **enabled_toolsets**: List of toolset names the agent can use
- **tool_permissions**: Toolset-specific permission settings
- **requires_approval**: Tools that need human approval before execution
- **max_tool_calls_per_message**: Limit tool calls per conversation turn

---

## API Endpoints

### Get Available Toolsets

```http
GET /api/tools/available
```

Returns all available toolsets and their tools.

**Response:**
```json
[
  {
    "name": "time_tools",
    "description": "Tools for working with dates and times",
    "tool_count": 4,
    "tools": [
      {
        "name": "get_current_time",
        "description": "Get the current date and time",
        "security_level": "safe",
        "requires_approval": false
      }
    ]
  }
]
```

### Get Agent Tool Configuration

```http
GET /api/tools/agents/{agent_id}/config
```

Returns the tool configuration for a specific agent.

### Update Agent Tool Configuration

```http
PUT /api/tools/agents/{agent_id}/config
```

**Request Body:**
```json
{
  "enabled_toolsets": ["filesystem_tools", "web_tools"],
  "tool_permissions": {
    "filesystem_tools": {
      "allowed_paths": ["/workspace"],
      "can_write": true
    }
  }
}
```

### Get Agent's Available Tools

```http
GET /api/tools/agents/{agent_id}/tools
```

Returns tools available to the agent in OpenAI function calling format.

### Get Tool Execution History

```http
GET /api/tools/executions?agent_id={agent_id}&limit=50
```

Returns recent tool executions for monitoring and debugging.

---

## Tool Reference

### Time Tools

#### get_current_time
Get the current date and time.

**Parameters:**
- `timezone` (optional): Timezone name (default: "UTC")

**Example:**
```python
{
  "tool_name": "get_current_time",
  "arguments": {"timezone": "UTC"}
}
```

#### calculate_date
Calculate a date by adding/subtracting time.

**Parameters:**
- `start_date` (optional): Starting date in ISO format
- `days` (optional): Days to add/subtract
- `weeks` (optional): Weeks to add/subtract
- `hours` (optional): Hours to add/subtract

#### format_date
Format a date to a specific format.

**Parameters:**
- `date`: Date to format (ISO format)
- `format`: Format string (e.g., "%Y-%m-%d")

#### parse_date
Parse a date string to ISO format.

**Parameters:**
- `date_string`: Date string to parse
- `format` (optional): Format string if known

---

### Filesystem Tools

#### read_file
Read file contents.

**Parameters:**
- `path`: File path
- `encoding` (optional): File encoding (default: "utf-8")

**Security:** Requires path in `allowed_paths`

#### write_file
Write content to a file.

**Parameters:**
- `path`: File path
- `content`: Content to write
- `encoding` (optional): File encoding

**Security:** Requires `can_write: true` and path in `allowed_paths`

#### list_directory
List files and folders in a directory.

**Parameters:**
- `path`: Directory path
- `include_hidden` (optional): Include hidden files

#### create_directory
Create a new directory.

**Parameters:**
- `path`: Directory path to create

#### delete_file
Delete a file (requires approval).

**Parameters:**
- `path`: File path to delete

**Security:** Requires `can_delete: true` and typically requires approval

#### move_file
Move or rename a file.

**Parameters:**
- `source`: Source file path
- `destination`: Destination file path

#### get_file_info
Get file metadata.

**Parameters:**
- `path`: File path

---

### Web Tools

#### search_web
Search the web using DuckDuckGo.

**Parameters:**
- `query`: Search query
- `num_results` (optional): Number of results (default: 5)

#### fetch_url
Fetch content from a URL.

**Parameters:**
- `url`: URL to fetch
- `method` (optional): HTTP method (default: "GET")

**Security:** Requires domain in `allowed_domains` or `*` for all

#### api_request
Make an HTTP API request.

**Parameters:**
- `url`: API endpoint URL
- `method` (optional): HTTP method (GET, POST, PUT, DELETE, PATCH)
- `headers` (optional): HTTP headers
- `body` (optional): Request body for POST/PUT/PATCH

#### download_file
Download a file from a URL.

**Parameters:**
- `url`: URL of file to download
- `destination`: Local path to save file

---

### Data Tools

#### parse_json
Parse JSON string into structured data.

**Parameters:**
- `json_string`: JSON string to parse

#### parse_csv
Parse CSV string into structured data.

**Parameters:**
- `csv_string`: CSV string to parse
- `has_header` (optional): Whether CSV has header row (default: true)
- `delimiter` (optional): CSV delimiter (default: ",")

#### convert_format
Convert between data formats.

**Parameters:**
- `data`: Data to convert
- `from_format`: Source format (json, csv)
- `to_format`: Target format (json, csv)

#### extract_text
Extract plain text from structured data.

**Parameters:**
- `data`: Data to extract text from
- `format` (optional): Data format (default: "json")

---

### System Tools

#### get_system_info
Get system information.

**Parameters:** None

**Returns:** Platform, Python version, architecture, etc.

#### get_environment_var
Get an environment variable value.

**Parameters:**
- `name`: Environment variable name
- `default` (optional): Default value if not found

**Security:** Blocks sensitive variables (PASSWORD, SECRET, KEY, etc.)

#### calculate_math
Evaluate a mathematical expression.

**Parameters:**
- `expression`: Math expression (e.g., "2 + 2 * 3")

**Supported functions:** abs, round, min, max, sum, sqrt, pow, sin, cos, tan, log, exp, floor, ceil

---

### Memory Tools

#### store_memory
Store information in agent's long-term memory.

**Parameters:**
- `content`: Information to remember
- `tags` (optional): Tags for categorization
- `importance` (optional): Importance level 1-10 (default: 5)

#### retrieve_memory
Retrieve a specific memory by ID.

**Parameters:**
- `memory_id`: Memory ID

#### search_memory
Search through stored memories.

**Parameters:**
- `query` (optional): Search query
- `tags` (optional): Filter by tags
- `min_importance` (optional): Minimum importance level
- `limit` (optional): Max results (default: 10)

#### list_memories
List all stored memories.

**Parameters:**
- `limit` (optional): Max results (default: 20)
- `sort_by` (optional): Sort field (created_at, importance, accessed_count)

---

## Usage Examples

### Python API Usage

```python
from app.llm.tools import tool_registry, tool_executor
from uuid import UUID

# Get tools for agent
agent_config = {
    "enabled_toolsets": ["time_tools", "filesystem_tools"],
    "tool_permissions": {
        "filesystem_tools": {
            "allowed_paths": ["/workspace"],
            "can_write": True
        }
    }
}

tools = tool_registry.get_tools_for_agent(agent_config)

# Execute a tool
result = await tool_executor.execute_tool(
    tool_name="get_current_time",
    arguments={},
    agent_id=agent_id,
    agent_config=agent_config
)

print(result)
```

### LLM Integration

```python
from app.llm.client import llm_client

# Chat with tools enabled
response = await llm_client.chat_with_tools(
    messages=[
        {"role": "user", "content": "What time is it and list files in /tmp?"}
    ],
    agent_id=agent_id,
    agent_config=agent_config,
    model="gpt-4"
)

print(response["content"])
print(f"Tool executions: {len(response['tool_executions'])}")
```

### REST API Usage

```bash
# Get available toolsets
curl http://localhost:8000/api/tools/available

# Update agent tool config
curl -X PUT http://localhost:8000/api/tools/agents/{agent_id}/config \
  -H "Content-Type: application/json" \
  -d '{
    "enabled_toolsets": ["filesystem_tools", "web_tools"],
    "tool_permissions": {
      "filesystem_tools": {
        "allowed_paths": ["/workspace"],
        "can_write": true
      }
    }
  }'

# Get tool execution history
curl http://localhost:8000/api/tools/executions?agent_id={agent_id}&limit=10
```

---

## Security Best Practices

### 1. Principle of Least Privilege
Only enable toolsets that the agent actually needs.

```json
{
  "enabled_toolsets": ["time_tools"],  // Only time tools, nothing else
  "tool_permissions": {}
}
```

### 2. Path Whitelisting
Always specify allowed paths for filesystem operations.

```json
{
  "tool_permissions": {
    "filesystem_tools": {
      "allowed_paths": ["/workspace/agent1"],  // Specific directory only
      "can_write": true,
      "can_delete": false  // Prevent deletions
    }
  }
}
```

### 3. Domain Whitelisting
Restrict web access to specific domains.

```json
{
  "tool_permissions": {
    "web_tools": {
      "allowed_domains": ["api.example.com"],  // Specific domain only
      "max_requests_per_minute": 10  // Rate limiting
    }
  }
}
```

### 4. Approval Workflows
Require approval for dangerous operations.

```json
{
  "requires_approval": ["delete_file", "execute_bash", "api_request"]
}
```

### 5. Rate Limiting
Prevent abuse with rate limits.

```json
{
  "tool_permissions": {
    "web_tools": {
      "max_requests_per_minute": 30
    }
  },
  "max_tool_calls_per_message": 5
}
```

---

## Creating Custom Tools

### 1. Create Tool Class

```python
from app.llm.tools.base import BaseTool

class MyCustomTool(BaseTool):
    def __init__(self):
        super().__init__()
        self.name = "my_custom_tool"
        self.description = "Does something custom"
        self.parameters = {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "First parameter"
                }
            },
            "required": ["param1"]
        }
        self.security_level = "safe"
    
    async def execute(self, param1: str, **kwargs):
        # Your implementation here
        return {"result": f"Processed: {param1}"}
```

### 2. Create Toolset

```python
from app.llm.tools.base import BaseToolset

class MyCustomToolset(BaseToolset):
    def __init__(self):
        super().__init__()
        self.name = "my_custom_tools"
        self.description = "My custom tools"
        self.tools = [
            MyCustomTool()
        ]
```

### 3. Register Toolset

```python
from app.llm.tools import tool_registry

tool_registry.register_toolset(MyCustomToolset())
```

---

## Monitoring and Debugging

### View Tool Execution Logs

```python
from app.models import ToolExecution
from app.database import SessionLocal

db = SessionLocal()
executions = db.query(ToolExecution).filter(
    ToolExecution.agent_id == agent_id
).order_by(ToolExecution.created_at.desc()).limit(10).all()

for execution in executions:
    print(f"{execution.tool_name}: {execution.status}")
    print(f"  Arguments: {execution.arguments}")
    print(f"  Result: {execution.result}")
    print(f"  Time: {execution.execution_time_ms}ms")
```

### Check Tool Availability

```python
from app.llm.tools import tool_registry

# List all toolsets
toolsets = tool_registry.list_available_toolsets()
for toolset in toolsets:
    print(f"{toolset['name']}: {toolset['tool_count']} tools")

# Check specific tool
tool = tool_registry.get_tool("get_current_time")
if tool:
    print(f"Tool found: {tool.description}")
```

---

## Troubleshooting

### Tool Not Available
- Check if toolset is in `enabled_toolsets`
- Verify tool name spelling
- Ensure tool is registered in registry

### Permission Denied
- Check `tool_permissions` configuration
- Verify paths are in `allowed_paths`
- Check if `can_write` or `can_delete` is enabled

### Rate Limit Exceeded
- Reduce tool call frequency
- Increase `max_requests_per_minute`
- Add delays between calls

### Tool Execution Failed
- Check tool execution logs
- Verify arguments are correct
- Check for network/filesystem issues
- Review error messages in response

---

## Future Enhancements

- Docker-based sandboxing for code execution
- Advanced toolsets (database, email, Slack)
- Tool result caching
- Background job queue for long-running tools
- Tool usage analytics dashboard
- Custom tool marketplace

