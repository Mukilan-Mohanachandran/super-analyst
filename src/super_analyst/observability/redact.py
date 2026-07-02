"""Truncate and redact values before exporting to observability backends."""

from __future__ import annotations

import json
from typing import Any

MAX_ATTR_CHARS = 4000
MAX_SQL_CHARS = 2000


def truncate_text(text: str, limit: int = MAX_ATTR_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def redact_sql(sql: str) -> str:
    return truncate_text(sql.strip(), MAX_SQL_CHARS)


def summarize_mcp_arguments(name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    args = arguments or {}
    if name == "execute_sql":
        sql = str(args.get("sql", ""))
        return {"sql": redact_sql(sql)}
    if name == "explain_query":
        return {"sql": redact_sql(str(args.get("sql", "")))}
    try:
        serialized = json.dumps(args, default=str)
    except TypeError:
        serialized = str(args)
    return {"arguments": truncate_text(serialized)}


def summarize_mcp_result(name: str, result: Any, *, error_type: str | None = None) -> dict[str, Any]:
    if error_type:
        return {"error_type": error_type}
    if name == "execute_sql" and isinstance(result, dict):
        return {
            "row_count": result.get("row_count"),
            "execution_ms": result.get("execution_ms"),
            "columns": len(result.get("columns") or []),
        }
    try:
        serialized = json.dumps(result, default=str)
    except TypeError:
        serialized = str(result)
    return {"result": truncate_text(serialized)}


def redact_user_query(query: str) -> str:
    return truncate_text(query.strip(), 500)


def summarize_raw_result(raw: dict[str, Any] | None) -> str:
    if not raw:
        return ""
    summary = {
        "row_count": raw.get("row_count"),
        "execution_ms": raw.get("execution_ms"),
        "columns": raw.get("columns"),
    }
    return truncate_text(json.dumps(summary, default=str))


def summarize_sql_draft(sql: str) -> str:
    return redact_sql(sql) if sql else ""
