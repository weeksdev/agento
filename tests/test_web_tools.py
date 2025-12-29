import importlib.util

import pytest

from app.llm.tools.web_tools import (
    SearchWebTool,
    FetchUrlTool,
    ApiRequestTool,
    DownloadFileTool,
)


@pytest.mark.asyncio
async def test_fetch_url(http_server_url):
    tool = FetchUrlTool()
    result = await tool.execute(url=f"{http_server_url}/json", method="GET")

    assert result["success"] is True
    assert result["status_code"] == 200
    assert "content" in result


@pytest.mark.asyncio
async def test_api_request_post(http_server_url):
    tool = ApiRequestTool()
    result = await tool.execute(
        url=f"{http_server_url}/echo",
        method="POST",
        body={"message": "hi"},
    )

    assert result["success"] is True
    assert result["status_code"] == 200
    assert result["data"]["received"]["message"] == "hi"


@pytest.mark.asyncio
async def test_download_file(http_server_url, tmp_path):
    tool = DownloadFileTool()
    destination = tmp_path / "downloaded.bin"

    result = await tool.execute(
        url=f"{http_server_url}/file",
        destination=str(destination),
    )

    assert result["success"] is True
    assert destination.exists()
    assert destination.read_bytes() == b"sample file"


@pytest.mark.asyncio
async def test_search_web_handles_missing_dependency():
    tool = SearchWebTool()
    has_dependency = importlib.util.find_spec("duckduckgo_search") is not None

    result = await tool.execute(query="example", num_results=1)

    assert "success" in result
    assert result["query"] == "example"

    if has_dependency:
        assert "results" in result or "error" in result
    else:
        assert result["success"] is False
        assert "error" in result


def test_web_tool_permission_validation():
    tool = FetchUrlTool()
    agent_config = {
        "tool_permissions": {
            "web_tools": {
                "allowed_domains": ["example.com"],
            }
        }
    }

    allowed, error = tool.validate_permissions(
        agent_config, {"url": "https://example.com/path"}
    )
    assert allowed is True
    assert error is None

    denied, error = tool.validate_permissions(
        agent_config, {"url": "https://invalid.example.org"}
    )
    assert denied is False
    assert "not in allowed domains" in error
