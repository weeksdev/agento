import importlib.util

import pytest

from app.llm.tools.time_tools import (
    GetCurrentTimeTool,
    CalculateDateTool,
    FormatDateTool,
    ParseDateTool,
)


@pytest.mark.asyncio
async def test_get_current_time():
    tool = GetCurrentTimeTool()
    result = await tool.execute()

    assert "timestamp" in result
    assert "unix_timestamp" in result
    assert result["timezone"] == "UTC"
    assert "human_readable" in result


@pytest.mark.asyncio
async def test_calculate_date_with_offset():
    tool = CalculateDateTool()
    result = await tool.execute(
        start_date="2024-01-01T00:00:00",
        days=2,
        weeks=1,
        hours=3,
    )

    assert result["days_changed"] == 9
    assert result["result_date"].startswith("2024-01-")
    assert "human_readable" in result


@pytest.mark.asyncio
async def test_format_date():
    tool = FormatDateTool()
    result = await tool.execute(
        date="2024-01-15T10:30:00",
        format="%Y/%m/%d",
    )

    assert result["formatted_date"] == "2024/01/15"
    assert result["format_used"] == "%Y/%m/%d"


@pytest.mark.asyncio
async def test_parse_date_success_and_failure():
    tool = ParseDateTool()

    has_dependency = importlib.util.find_spec("dateutil") is not None
    if not has_dependency:
        with pytest.raises(ModuleNotFoundError):
            await tool.execute("January 15, 2024")
        return

    success = await tool.execute("January 15, 2024")
    assert success["parsed_successfully"] is True
    assert "iso_format" in success

    failure = await tool.execute("not-a-date")
    assert failure["parsed_successfully"] is False
    assert "error" in failure
