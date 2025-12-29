import json
from uuid import uuid4

import pytest

from app.llm.tools import tool_registry
from app.llm.tools.tool_executor import ToolExecutor


def test_tool_registry_lists_toolsets():
    toolsets = tool_registry.get_all_toolsets()
    assert "time_tools" in toolsets
    assert "filesystem_tools" in toolsets

    tools = tool_registry.get_all_tools()
    assert "get_current_time" in tools
    assert "write_file" in tools

    agent_config = {"enabled_toolsets": ["time_tools"]}
    definitions = tool_registry.get_tools_for_agent(agent_config)
    names = {tool["function"]["name"] for tool in definitions}
    assert "get_current_time" in names
    assert "write_file" not in names


@pytest.mark.asyncio
async def test_tool_executor_success_and_disabled_toolset():
    executor = ToolExecutor()
    agent_id = uuid4()

    success = await executor.execute_tool(
        tool_name="get_current_time",
        arguments={},
        agent_id=agent_id,
        agent_config={"enabled_toolsets": ["time_tools"]},
    )
    assert success["status"] == "success"
    assert "result" in success

    blocked = await executor.execute_tool(
        tool_name="get_current_time",
        arguments={},
        agent_id=agent_id,
        agent_config={"enabled_toolsets": []},
    )
    assert blocked["status"] == "error"
    assert "not enabled" in blocked["error"]


@pytest.mark.asyncio
async def test_tool_executor_requires_approval(tmp_path):
    executor = ToolExecutor()
    agent_id = uuid4()
    delete_path = tmp_path / "delete-me.txt"
    delete_path.write_text("cleanup", encoding="utf-8")

    agent_config = {
        "enabled_toolsets": ["filesystem_tools"],
        "requires_approval": ["delete_file"],
        "tool_permissions": {
            "filesystem_tools": {
                "allowed_paths": [str(tmp_path)],
                "can_write": True,
                "can_delete": True,
            }
        },
    }

    result = await executor.execute_tool(
        tool_name="delete_file",
        arguments={"path": str(delete_path)},
        agent_id=agent_id,
        agent_config=agent_config,
    )

    assert result["status"] == "pending_approval"
    assert result["tool_name"] == "delete_file"


@pytest.mark.asyncio
async def test_execute_tool_calls_and_retries():
    executor = ToolExecutor()
    agent_id = uuid4()

    tool_calls = [
        {
            "id": "1",
            "function": {
                "name": "get_current_time",
                "arguments": json.dumps({}),
            },
        }
    ]

    results = await executor.execute_tool_calls(
        tool_calls=tool_calls,
        agent_id=agent_id,
        agent_config={"enabled_toolsets": ["time_tools"]},
    )
    assert results[0]["status"] == "success"
    assert results[0]["tool_call_id"] == "1"

    retry_result = await executor.execute_with_retries(
        tool_name="missing_tool",
        arguments={},
        agent_id=agent_id,
        agent_config={"enabled_toolsets": ["time_tools"]},
        max_retries=2,
    )
    assert retry_result["status"] == "error"
