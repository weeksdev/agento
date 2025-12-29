#!/usr/bin/env python3
"""Test script for toolset system."""
import sys
import os
import asyncio
from uuid import uuid4

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.llm.tools import tool_registry, tool_executor


async def test_time_tools():
    """Test time tools."""
    print("\n" + "=" * 60)
    print("Testing Time Tools")
    print("=" * 60)
    
    agent_id = uuid4()
    agent_config = {
        "enabled_toolsets": ["time_tools"],
        "tool_permissions": {}
    }
    
    # Test get_current_time
    print("\n1. Testing get_current_time...")
    result = await tool_executor.execute_tool(
        tool_name="get_current_time",
        arguments={},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    
    # Test calculate_date
    print("\n2. Testing calculate_date...")
    result = await tool_executor.execute_tool(
        tool_name="calculate_date",
        arguments={"days": 7, "weeks": 2},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")


async def test_filesystem_tools():
    """Test filesystem tools."""
    print("\n" + "=" * 60)
    print("Testing Filesystem Tools")
    print("=" * 60)
    
    agent_id = uuid4()
    agent_config = {
        "enabled_toolsets": ["filesystem_tools"],
        "tool_permissions": {
            "filesystem_tools": {
                "allowed_paths": ["/tmp"],
                "can_write": True,
                "can_delete": False
            }
        }
    }
    
    # Test write_file
    print("\n1. Testing write_file...")
    result = await tool_executor.execute_tool(
        tool_name="write_file",
        arguments={
            "path": "/tmp/test_toolset.txt",
            "content": "Hello from toolset system!"
        },
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    
    # Test read_file
    print("\n2. Testing read_file...")
    result = await tool_executor.execute_tool(
        tool_name="read_file",
        arguments={"path": "/tmp/test_toolset.txt"},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    
    # Test list_directory
    print("\n3. Testing list_directory...")
    result = await tool_executor.execute_tool(
        tool_name="list_directory",
        arguments={"path": "/tmp"},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: Found {result.get('result', {}).get('count', 0)} entries")


async def test_data_tools():
    """Test data processing tools."""
    print("\n" + "=" * 60)
    print("Testing Data Tools")
    print("=" * 60)
    
    agent_id = uuid4()
    agent_config = {
        "enabled_toolsets": ["data_tools"],
        "tool_permissions": {}
    }
    
    # Test parse_json
    print("\n1. Testing parse_json...")
    result = await tool_executor.execute_tool(
        tool_name="parse_json",
        arguments={"json_string": '{"name": "Test", "value": 123}'},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    
    # Test parse_csv
    print("\n2. Testing parse_csv...")
    csv_data = "name,age,city\nAlice,30,NYC\nBob,25,LA"
    result = await tool_executor.execute_tool(
        tool_name="parse_csv",
        arguments={"csv_string": csv_data},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: Parsed {result.get('result', {}).get('row_count', 0)} rows")


async def test_system_tools():
    """Test system tools."""
    print("\n" + "=" * 60)
    print("Testing System Tools")
    print("=" * 60)
    
    agent_id = uuid4()
    agent_config = {
        "enabled_toolsets": ["system_tools"],
        "tool_permissions": {}
    }
    
    # Test get_system_info
    print("\n1. Testing get_system_info...")
    result = await tool_executor.execute_tool(
        tool_name="get_system_info",
        arguments={},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    
    # Test calculate_math
    print("\n2. Testing calculate_math...")
    result = await tool_executor.execute_tool(
        tool_name="calculate_math",
        arguments={"expression": "2 + 2 * 3"},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")


async def test_memory_tools():
    """Test memory tools."""
    print("\n" + "=" * 60)
    print("Testing Memory Tools")
    print("=" * 60)
    
    agent_id = uuid4()
    agent_config = {
        "enabled_toolsets": ["memory_tools"],
        "tool_permissions": {}
    }
    
    # Test store_memory
    print("\n1. Testing store_memory...")
    result = await tool_executor.execute_tool(
        tool_name="store_memory",
        arguments={
            "content": "Remember that the user prefers Python over JavaScript",
            "tags": ["preference", "programming"],
            "importance": 8,
            "agent_id": agent_id
        },
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    memory_id = result.get("result", {}).get("memory_id")
    
    # Test search_memory
    print("\n2. Testing search_memory...")
    result = await tool_executor.execute_tool(
        tool_name="search_memory",
        arguments={
            "query": "Python",
            "agent_id": agent_id
        },
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: Found {result.get('result', {}).get('count', 0)} memories")
    
    # Test list_memories
    print("\n3. Testing list_memories...")
    result = await tool_executor.execute_tool(
        tool_name="list_memories",
        arguments={"agent_id": agent_id},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")


async def test_tool_registry():
    """Test tool registry."""
    print("\n" + "=" * 60)
    print("Testing Tool Registry")
    print("=" * 60)
    
    # List all toolsets
    print("\n1. Available toolsets:")
    toolsets = tool_registry.list_available_toolsets()
    for toolset in toolsets:
        print(f"   - {toolset['name']}: {toolset['tool_count']} tools")
    
    # Get tools for agent config
    print("\n2. Tools for agent with filesystem and time enabled:")
    agent_config = {
        "enabled_toolsets": ["filesystem_tools", "time_tools"]
    }
    tools = tool_registry.get_tools_for_agent(agent_config)
    print(f"   Total tools available: {len(tools)}")
    for tool in tools[:3]:  # Show first 3
        print(f"   - {tool['function']['name']}: {tool['function']['description']}")


async def test_security():
    """Test security features."""
    print("\n" + "=" * 60)
    print("Testing Security Features")
    print("=" * 60)
    
    agent_id = uuid4()
    
    # Test 1: Disabled toolset
    print("\n1. Testing disabled toolset (should fail)...")
    agent_config = {
        "enabled_toolsets": [],  # No toolsets enabled
        "tool_permissions": {}
    }
    result = await tool_executor.execute_tool(
        tool_name="get_current_time",
        arguments={},
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    
    # Test 2: Path restriction
    print("\n2. Testing path restriction (should fail)...")
    agent_config = {
        "enabled_toolsets": ["filesystem_tools"],
        "tool_permissions": {
            "filesystem_tools": {
                "allowed_paths": ["/tmp"],
                "can_write": True
            }
        }
    }
    result = await tool_executor.execute_tool(
        tool_name="read_file",
        arguments={"path": "/etc/passwd"},  # Not in allowed paths
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")
    
    # Test 3: Write permission check
    print("\n3. Testing write permission (should fail)...")
    agent_config = {
        "enabled_toolsets": ["filesystem_tools"],
        "tool_permissions": {
            "filesystem_tools": {
                "allowed_paths": ["/tmp"],
                "can_write": False  # Write disabled
            }
        }
    }
    result = await tool_executor.execute_tool(
        tool_name="write_file",
        arguments={
            "path": "/tmp/test.txt",
            "content": "test"
        },
        agent_id=agent_id,
        agent_config=agent_config
    )
    print(f"   Result: {result}")


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("TOOLSET SYSTEM TEST SUITE")
    print("=" * 60)
    
    try:
        await test_tool_registry()
        await test_time_tools()
        await test_filesystem_tools()
        await test_data_tools()
        await test_system_tools()
        await test_memory_tools()
        await test_security()
        
        print("\n" + "=" * 60)
        print("ALL TESTS COMPLETED!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

