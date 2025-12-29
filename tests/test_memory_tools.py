import pytest

from app.llm.tools.memory_tools import (
    StoreMemoryTool,
    RetrieveMemoryTool,
    SearchMemoryTool,
    ListMemoriesTool,
)


@pytest.mark.asyncio
async def test_store_and_retrieve_memory():
    agent_id = "00000000-0000-0000-0000-000000000001"
    store_tool = StoreMemoryTool()
    retrieve_tool = RetrieveMemoryTool()

    failure = await store_tool.execute(content="hello")
    assert failure["success"] is False

    stored = await store_tool.execute(
        content="Remember this",
        tags=["note"],
        importance=7,
        agent_id=agent_id,
    )
    assert stored["success"] is True

    retrieved = await retrieve_tool.execute(
        memory_id=stored["memory_id"],
        agent_id=agent_id,
    )
    assert retrieved["success"] is True
    assert retrieved["memory"]["content"] == "Remember this"
    assert retrieved["memory"]["accessed_count"] == 1


@pytest.mark.asyncio
async def test_search_and_list_memories():
    agent_id = "00000000-0000-0000-0000-000000000002"
    store_tool = StoreMemoryTool()
    search_tool = SearchMemoryTool()
    list_tool = ListMemoriesTool()

    await store_tool.execute(
        content="Alpha memory",
        tags=["alpha"],
        importance=3,
        agent_id=agent_id,
    )
    await store_tool.execute(
        content="Beta memory",
        tags=["beta"],
        importance=9,
        agent_id=agent_id,
    )

    search = await search_tool.execute(
        query="beta",
        agent_id=agent_id,
    )
    assert search["success"] is True
    assert search["count"] == 1
    assert "Beta" in search["memories"][0]["content"]

    tagged = await search_tool.execute(
        tags=["alpha"],
        agent_id=agent_id,
    )
    assert tagged["count"] == 1

    listed = await list_tool.execute(limit=10, sort_by="importance", agent_id=agent_id)
    assert listed["success"] is True
    assert listed["total_count"] == 2
    assert listed["memories"][0]["importance"] >= listed["memories"][1]["importance"]
