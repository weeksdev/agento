import os

import pytest

from app.llm.tools.system_tools import (
    GetSystemInfoTool,
    GetEnvironmentVarTool,
    CalculateMathTool,
)


@pytest.mark.asyncio
async def test_get_system_info():
    tool = GetSystemInfoTool()
    result = await tool.execute()

    assert "platform" in result
    assert "python_version" in result
    assert "hostname" in result


def test_get_environment_var_validation():
    tool = GetEnvironmentVarTool()
    allowed, error = tool.validate_permissions({}, {"name": "SAFE_NAME"})
    assert allowed is True
    assert error is None

    allowed, error = tool.validate_permissions({}, {"name": "API_KEY"})
    assert allowed is False
    assert "restricted" in error


@pytest.mark.asyncio
async def test_get_environment_var_value_and_default():
    tool = GetEnvironmentVarTool()
    os.environ["TEST_ENV_VAR"] = "value"

    result = await tool.execute(name="TEST_ENV_VAR", default="fallback")
    assert result["found"] is True
    assert result["value"] == "value"

    missing = await tool.execute(name="MISSING_ENV_VAR", default="fallback")
    assert missing["found"] is False
    assert missing["value"] == "fallback"


@pytest.mark.asyncio
async def test_calculate_math_success_and_error():
    tool = CalculateMathTool()

    result = await tool.execute(expression="2 + 2")
    assert result["success"] is True
    assert result["result"] == 4

    failure = await tool.execute(expression="unknown(2)")
    assert failure["success"] is False
    assert "error" in failure
