import json

import pytest

from app.llm.tools.data_tools import (
    ParseJsonTool,
    ParseCsvTool,
    ConvertFormatTool,
    ExtractTextTool,
)


@pytest.mark.asyncio
async def test_parse_json_success_and_error():
    tool = ParseJsonTool()

    payload = {"name": "Ada", "age": 42}
    result = await tool.execute(json_string=json.dumps(payload))
    assert result["success"] is True
    assert result["data"] == payload
    assert result["data_type"] == "dict"

    failure = await tool.execute(json_string="{bad json}")
    assert failure["success"] is False
    assert "Invalid JSON" in failure["error"]


@pytest.mark.asyncio
async def test_parse_csv_with_and_without_header():
    tool = ParseCsvTool()

    csv_with_header = "name,age\nAda,42\nBob,33"
    result = await tool.execute(csv_string=csv_with_header, has_header=True)
    assert result["success"] is True
    assert result["headers"] == ["name", "age"]
    assert result["row_count"] == 2
    assert result["data"][0] == {"name": "Ada", "age": "42"}

    csv_no_header = "Ada,42\nBob,33"
    result = await tool.execute(csv_string=csv_no_header, has_header=False)
    assert result["success"] is True
    assert result["row_count"] == 2
    assert result["data"][0] == ["Ada", "42"]


@pytest.mark.asyncio
async def test_convert_format_json_and_csv():
    tool = ConvertFormatTool()

    json_payload = json.dumps([{"name": "Ada", "age": 42}])
    to_csv = await tool.execute(
        data=json_payload,
        from_format="json",
        to_format="csv",
    )
    assert to_csv["success"] is True
    assert "name" in to_csv["converted_data"]

    csv_payload = "name,age\nAda,42"
    to_json = await tool.execute(
        data=csv_payload,
        from_format="csv",
        to_format="json",
    )
    assert to_json["success"] is True
    assert "Ada" in to_json["converted_data"]

    unsupported = await tool.execute(
        data=json_payload,
        from_format="json",
        to_format="xml",
    )
    assert unsupported["success"] is False


@pytest.mark.asyncio
async def test_extract_text_from_json_and_csv():
    tool = ExtractTextTool()

    json_payload = json.dumps({"note": "Hello", "count": 3})
    json_result = await tool.execute(data=json_payload, format="json")
    assert json_result["success"] is True
    assert "Hello" in json_result["text"]

    csv_payload = "greeting\nHello"
    csv_result = await tool.execute(data=csv_payload, format="csv")
    assert csv_result["success"] is True
    assert csv_result["text_parts"][0] == "greeting"
