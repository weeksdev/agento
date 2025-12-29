import os

import pytest

from app.llm.tools.filesystem_tools import (
    ReadFileTool,
    WriteFileTool,
    ListDirectoryTool,
    CreateDirectoryTool,
    DeleteFileTool,
    MoveFileTool,
    GetFileInfoTool,
)


@pytest.mark.asyncio
async def test_write_and_read_file(tmp_path):
    writer = WriteFileTool()
    reader = ReadFileTool()

    file_path = tmp_path / "sample.txt"
    content = "hello world"

    write_result = await writer.execute(path=str(file_path), content=content)
    assert write_result["success"] is True
    assert write_result["bytes_written"] == len(content.encode("utf-8"))

    read_result = await reader.execute(path=str(file_path))
    assert read_result["success"] is True
    assert read_result["content"] == content


@pytest.mark.asyncio
async def test_list_directory_and_hidden_files(tmp_path):
    hidden_path = tmp_path / ".hidden"
    hidden_path.write_text("secret", encoding="utf-8")

    visible_path = tmp_path / "visible.txt"
    visible_path.write_text("visible", encoding="utf-8")

    tool = ListDirectoryTool()
    result = await tool.execute(path=str(tmp_path), include_hidden=False)
    names = {entry["name"] for entry in result["entries"]}
    assert "visible.txt" in names
    assert ".hidden" not in names

    with_hidden = await tool.execute(path=str(tmp_path), include_hidden=True)
    names = {entry["name"] for entry in with_hidden["entries"]}
    assert "visible.txt" in names
    assert ".hidden" in names


@pytest.mark.asyncio
async def test_create_move_delete_and_info(tmp_path):
    create_tool = CreateDirectoryTool()
    move_tool = MoveFileTool()
    delete_tool = DeleteFileTool()
    info_tool = GetFileInfoTool()

    nested_dir = tmp_path / "nested" / "dir"
    create_result = await create_tool.execute(path=str(nested_dir))
    assert create_result["success"] is True
    assert nested_dir.exists()

    source_file = tmp_path / "source.txt"
    source_file.write_text("data", encoding="utf-8")
    destination = tmp_path / "moved.txt"

    move_result = await move_tool.execute(
        source=str(source_file),
        destination=str(destination),
    )
    assert move_result["success"] is True
    assert destination.exists()

    info_result = await info_tool.execute(path=str(destination))
    assert info_result["success"] is True
    assert info_result["extension"] == ".txt"
    assert info_result["is_file"] is True

    delete_result = await delete_tool.execute(path=str(destination))
    assert delete_result["success"] is True
    assert destination.exists() is False


def test_filesystem_permission_validation(tmp_path):
    read_tool = ReadFileTool()
    write_tool = WriteFileTool()
    delete_tool = DeleteFileTool()

    agent_config = {
        "tool_permissions": {
            "filesystem_tools": {
                "allowed_paths": [str(tmp_path)],
                "can_write": True,
                "can_delete": True,
            }
        }
    }

    allowed, error = read_tool.validate_permissions(agent_config, {"path": str(tmp_path)})
    assert allowed is True
    assert error is None

    allowed, error = write_tool.validate_permissions(
        agent_config,
        {"path": str(tmp_path / "file.txt")},
    )
    assert allowed is True

    allowed, error = delete_tool.validate_permissions(
        agent_config,
        {"path": str(tmp_path / "file.txt")},
    )
    assert allowed is True

    denied, error = read_tool.validate_permissions(
        agent_config,
        {"path": "/tmp/not-allowed"},
    )
    assert denied is False
    assert "not in allowed paths" in error
