"""Typed wrappers around psql-mcp MCP tools with timeout handling."""

from __future__ import annotations

import asyncio
import json
import re
from typing import Any

from mcp import ClientSession
from mcp.types import TextContent

from super_analyst.config import Settings
from super_analyst.observability.bootstrap import is_observability_enabled
from super_analyst.observability.spans import trace_mcp_call

TIMEOUT_PATTERNS = (
    r"query execution timed out",
    r"canceling statement due to statement timeout",
    r"statement timeout",
    r"mcp call timed out",
)

COLUMN_ERROR_PATTERNS = (
    r"undefinedcolumn",
    r"undefinedtable",
    r"undefined function",
    r"column .+ does not exist",
    r"relation .+ does not exist",
    r"invalid input syntax",
    r"syntax error",
)


class McpToolError(Exception):
    def __init__(self, message: str, *, error_type: str = "other") -> None:
        super().__init__(message)
        self.error_type = error_type


class McpTools:
    def __init__(self, session: ClientSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings

    async def _call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        if is_observability_enabled():
            async with trace_mcp_call(name, arguments) as mcp_trace:
                result = await self._invoke_tool(name, arguments)
                mcp_trace.succeed(result)
                return result
        return await self._invoke_tool(name, arguments)

    async def _invoke_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        timeout = self._settings.mcp_call_timeout_sec or 35.0
        try:
            async with asyncio.timeout(timeout):
                result = await self._session.call_tool(name, arguments=arguments or {})
        except TimeoutError as exc:
            raise McpToolError(
                f"MCP call timed out after {timeout} seconds for tool '{name}'",
                error_type="timeout",
            ) from exc

        if result.isError:
            text = _extract_text(result.content)
            parsed = _parse_json(text)
            if isinstance(parsed, dict) and "error" in parsed:
                raise McpToolError(parsed["error"], error_type=classify_error(parsed["error"]))
            raise McpToolError(text or f"Tool '{name}' failed", error_type="other")

        text = _extract_text(result.content)
        return _parse_json(text)

    async def list_schemas(self) -> Any:
        return await self._call_tool("list_schemas")

    async def list_objects(
        self, schema_name: str, object_type: str = "table"
    ) -> Any:
        return await self._call_tool(
            "list_objects",
            {"schema_name": schema_name, "object_type": object_type},
        )

    async def get_object_details(
        self, schema_name: str, object_name: str, object_type: str = "table"
    ) -> Any:
        return await self._call_tool(
            "get_object_details",
            {
                "schema_name": schema_name,
                "object_name": object_name,
                "object_type": object_type,
            },
        )

    async def get_table_relationships(self, schema_name: str) -> Any:
        return await self._call_tool(
            "get_table_relationships", {"schema_name": schema_name}
        )

    async def search_objects(
        self, pattern: str, object_types: list[str] | None = None
    ) -> Any:
        return await self._call_tool(
            "search_objects",
            {
                "pattern": pattern,
                "object_types": object_types or ["table", "view"],
            },
        )

    async def sample_rows(
        self, schema_name: str, table_name: str, limit: int = 3
    ) -> Any:
        return await self._call_tool(
            "sample_rows",
            {
                "schema_name": schema_name,
                "table_name": table_name,
                "limit": limit,
            },
        )

    async def explain_query(self, sql: str) -> Any:
        return await self._call_tool("explain_query", {"sql": sql})

    async def execute_sql(self, sql: str) -> dict[str, Any]:
        result = await self._call_tool("execute_sql", {"sql": sql})
        if isinstance(result, dict) and "error" in result:
            raise McpToolError(result["error"], error_type=classify_error(result["error"]))
        if not isinstance(result, dict):
            return {"columns": [], "rows": [], "row_count": 0, "raw": result}
        return result


def _extract_text(content: list[Any]) -> str:
    parts: list[str] = []
    for block in content:
        if isinstance(block, TextContent):
            parts.append(block.text)
    return "\n".join(parts)


def _parse_json(text: str) -> Any:
    text = text.strip()
    if not text:
        return {}
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def is_db_error(result: Any) -> bool:
    if isinstance(result, dict) and "error" in result:
        return True
    if isinstance(result, McpToolError):
        return True
    if isinstance(result, str):
        return bool(re.search("|".join(TIMEOUT_PATTERNS + COLUMN_ERROR_PATTERNS), result, re.I))
    return False


def is_timeout_error(message: str | Exception) -> bool:
    text = str(message).lower()
    return any(re.search(pattern, text) for pattern in TIMEOUT_PATTERNS)


def classify_error(message: str | Exception) -> str:
    text = str(message).lower()
    if is_timeout_error(text):
        return "timeout"
    if any(re.search(pattern, text) for pattern in COLUMN_ERROR_PATTERNS):
        return "column_error"
    return "other"


def extract_sql(text: str) -> str:
    """Extract SQL from a fenced code block or return trimmed text."""
    fence = re.search(r"```(?:sql)?\s*\n?(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if fence:
        return fence.group(1).strip()
    return text.strip()
