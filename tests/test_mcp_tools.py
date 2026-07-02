"""Tests for MCP tool helpers."""

import pytest

from super_analyst.mcp.tools import (
    classify_error,
    extract_sql,
    is_db_error,
    is_timeout_error,
)


@pytest.mark.parametrize(
    "message",
    [
        "Query execution timed out after 30 seconds",
        "canceling statement due to statement timeout",
        "MCP call timed out after 35 seconds",
    ],
)
def test_is_timeout_error(message: str):
    assert is_timeout_error(message)


def test_is_timeout_error_false():
    assert not is_timeout_error('column "foo" does not exist')


@pytest.mark.parametrize(
    "message,expected",
    [
        ("Query execution timed out after 30 seconds", "timeout"),
        ('column "violation_date" does not exist', "column_error"),
        ("permission denied for table users", "other"),
    ],
)
def test_classify_error(message: str, expected: str):
    assert classify_error(message) == expected


def test_is_db_error_dict():
    assert is_db_error({"error": "something failed"})


def test_is_db_error_exception_type():
    from super_analyst.mcp.tools import McpToolError

    assert is_db_error(McpToolError("fail"))


def test_extract_sql_from_fence():
    text = "Here is the query:\n```sql\nSELECT COUNT(*) FROM public.violations;\n```"
    assert extract_sql(text) == "SELECT COUNT(*) FROM public.violations;"


def test_extract_sql_plain():
    assert extract_sql("SELECT 1") == "SELECT 1"
