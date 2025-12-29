# Toolset System Quick Start Guide

Get your agents using tools in 5 minutes!

---

## Step 1: Run Database Migration

Create the new toolset tables:

```bash
cd /Users/andrewweeks/repos/builder_agent
python scripts/migrate_toolsets.py
```

This creates:
- `tool_executions` table - Logs all tool usage
- `agent_memories` table - Stores agent memories

---

## Step 2: Configure an Agent with Tools

### Option A: Via API

```bash
# Update agent configuration
curl -X PUT http://localhost:8000/api/tools/agents/{agent_id}/config \
  -H "Content-Type: application/json" \
  -d '{
    "enabled_toolsets": ["time_tools", "filesystem_tools", "web_tools"],
    "tool_permissions": {
      "filesystem_tools": {
        "allowed_paths": ["/tmp", "/workspace"],
        "can_write": true,
        "can_delete": false
      },
      "web_tools": {
        "allowed_domains": ["*"],
        "max_requests_per_minute": 30
      }
    },
    "max_tool_calls_per_message": 10
  }'
```

### Option B: Via Database

```python
from app.database import SessionLocal
from app.models import Agent

db = SessionLocal()
agent = db.query(Agent).filter(Agent.id == agent_id).first()

agent.config = {
    "enabled_toolsets": ["time_tools", "filesystem_tools"],
    "tool_permissions": {
        "filesystem_tools": {
            "allowed_paths": ["/tmp"],
            "can_write": True
        }
    }
}

db.commit()
```

---

## Step 3: Test the Tools

### Run Test Suite

```bash
python scripts/test_toolsets.py
```

This will test all toolsets and show you how they work!

### Manual Test

```python
import asyncio
from uuid import uuid4
from app.llm.tools import tool_executor

async def test():
    agent_id = uuid4()
    agent_config = {
        "enabled_toolsets": ["time_tools"],
        "tool_permissions": {}
    }
    
    result = await tool_executor.execute_tool(
        tool_name="get_current_time",
        arguments={},
        agent_id=agent_id,
        agent_config=agent_config
    )
    
    print(result)

asyncio.run(test())
```

---

## Step 4: Use Tools in Chat

### Update Chat Handler

The LLM client now supports tools automatically! Just pass the agent config:

```python
from app.llm.client import llm_client

response = await llm_client.chat_with_tools(
    messages=[
        {"role": "user", "content": "What time is it?"}
    ],
    agent_id=agent.id,
    agent_config=agent.config,
    model=agent.model
)

print(response["content"])
print(f"Used {len(response['tool_executions'])} tools")
```

---

## Step 5: Monitor Tool Usage

### View Tool Executions

```bash
# Get recent tool executions
curl http://localhost:8000/api/tools/executions?limit=10

# Get executions for specific agent
curl http://localhost:8000/api/tools/executions?agent_id={agent_id}&limit=20
```

### Check Available Tools

```bash
# List all available toolsets
curl http://localhost:8000/api/tools/available

# Get tools for specific agent
curl http://localhost:8000/api/tools/agents/{agent_id}/tools
```

---

## Common Use Cases

### 1. File Management Agent

```json
{
  "enabled_toolsets": ["filesystem_tools"],
  "tool_permissions": {
    "filesystem_tools": {
      "allowed_paths": ["/workspace"],
      "can_write": true,
      "can_delete": false
    }
  }
}
```

**Example prompt:** "List all Python files in /workspace and create a summary.txt file"

### 2. Research Agent

```json
{
  "enabled_toolsets": ["web_tools", "data_tools"],
  "tool_permissions": {
    "web_tools": {
      "allowed_domains": ["*"],
      "max_requests_per_minute": 20
    }
  }
}
```

**Example prompt:** "Search for the latest Python frameworks and create a comparison table"

### 3. Data Analysis Agent

```json
{
  "enabled_toolsets": ["filesystem_tools", "data_tools", "system_tools"],
  "tool_permissions": {
    "filesystem_tools": {
      "allowed_paths": ["/data"],
      "can_write": true
    }
  }
}
```

**Example prompt:** "Read data.csv, parse it, and calculate the average of column X"

### 4. Personal Assistant Agent

```json
{
  "enabled_toolsets": ["time_tools", "memory_tools", "web_tools"],
  "tool_permissions": {
    "web_tools": {
      "allowed_domains": ["*"],
      "max_requests_per_minute": 10
    }
  }
}
```

**Example prompt:** "Remember that I prefer meetings in the morning. What time is it now?"

---

## Available Toolsets

| Toolset | Best For | Tools |
|---------|----------|-------|
| `time_tools` | Scheduling, timestamps | 4 tools |
| `filesystem_tools` | File operations | 7 tools |
| `web_tools` | Web scraping, APIs | 4 tools |
| `data_tools` | Data processing | 4 tools |
| `system_tools` | System info, math | 3 tools |
| `memory_tools` | Long-term memory | 4 tools |

**Total: 26 tools across 6 toolsets**

---

## Security Tips

### ✅ DO:
- Whitelist specific paths for filesystem access
- Use domain whitelisting for web tools
- Set rate limits to prevent abuse
- Start with minimal permissions
- Enable only needed toolsets
- Monitor tool execution logs

### ❌ DON'T:
- Give unrestricted filesystem access
- Allow deletion without approval
- Skip rate limiting for web tools
- Enable all toolsets by default
- Ignore security warnings

---

## Troubleshooting

### "Tool not found"
- Check if toolset is in `enabled_toolsets`
- Verify tool name spelling

### "Permission denied"
- Check `tool_permissions` for the toolset
- Verify paths/domains are whitelisted

### "Rate limit exceeded"
- Increase `max_requests_per_minute`
- Add delays between tool calls

### Tools not working in chat
- Ensure agent.config is properly set
- Check that model supports function calling
- Verify tools are passed to LLM client

---

## Next Steps

1. **Read Full Documentation:** See `TOOLSET_USAGE_GUIDE.md` for complete reference
2. **Create Custom Tools:** Follow the custom tool creation guide
3. **Build Advanced Agents:** Combine multiple toolsets
4. **Monitor Performance:** Use tool execution logs
5. **Optimize Permissions:** Fine-tune security settings

---

## Example: Complete Agent Setup

```python
from app.database import SessionLocal
from app.models import Agent
from app.llm.client import llm_client
import asyncio

async def create_and_test_agent():
    db = SessionLocal()
    
    # Create agent
    agent = Agent(
        name="Research Assistant",
        model="gpt-4",
        system_prompt="You are a helpful research assistant.",
        config={
            "enabled_toolsets": ["web_tools", "data_tools", "memory_tools"],
            "tool_permissions": {
                "web_tools": {
                    "allowed_domains": ["*"],
                    "max_requests_per_minute": 20
                }
            },
            "max_tool_calls_per_message": 10
        }
    )
    
    db.add(agent)
    db.commit()
    db.refresh(agent)
    
    # Test agent with tools
    response = await llm_client.chat_with_tools(
        messages=[
            {"role": "user", "content": "Search for Python 3.12 new features"}
        ],
        agent_id=agent.id,
        agent_config=agent.config,
        model=agent.model
    )
    
    print(f"Response: {response['content']}")
    print(f"Tool calls: {len(response['tool_executions'])}")
    
    db.close()

asyncio.run(create_and_test_agent())
```

---

## Support

- **Full Documentation:** `documentation/TOOLSET_USAGE_GUIDE.md`
- **Task List:** `tasks/TOOLSET_IMPLEMENTATION.md`
- **Progress:** `progress/TOOLSET_PROGRESS.md`
- **Test Suite:** `scripts/test_toolsets.py`

Happy building! 🚀

