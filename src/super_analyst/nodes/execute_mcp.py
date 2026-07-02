"""MCP SQL execution node."""

from __future__ import annotations

from super_analyst.mcp.tools import McpToolError, McpTools, classify_error
from super_analyst.state import AgentState


def create_execute_mcp_node(mcp: McpTools):
    async def execute_mcp(state: AgentState) -> dict:
        sql = state.get("sql_draft", "").strip()
        if not sql:
            return {
                "db_error": "No SQL was generated",
                "error_type": "other",
                "retry_count": state.get("retry_count", 0) + 1,
            }

        try:
            raw_result = await mcp.execute_sql(sql)
            return {
                "raw_result": raw_result,
                "db_error": None,
                "error_type": None,
            }
        except McpToolError as exc:
            return {
                "db_error": str(exc),
                "error_type": exc.error_type,
                "retry_count": state.get("retry_count", 0) + 1,
            }
        except Exception as exc:
            return {
                "db_error": str(exc),
                "error_type": classify_error(exc),
                "retry_count": state.get("retry_count", 0) + 1,
            }

    return execute_mcp
