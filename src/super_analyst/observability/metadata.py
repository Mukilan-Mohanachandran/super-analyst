"""Build turn-level metadata for Langfuse traces and scores."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from super_analyst.observability.context import TurnContext
from super_analyst.state import AgentState


@dataclass(frozen=True)
class TurnTimings:
    total_ms: float


def derive_outcome(state: AgentState) -> str:
    intent = state.get("intent", "analytics")
    if intent in ("conversational", "meta", "off_scope"):
        return intent
    if state.get("raw_result") and not state.get("db_error"):
        return "success"
    if state.get("error_type") == "timeout":
        return "timeout"
    if state.get("db_error"):
        return "db_error"
    if state.get("final_response"):
        return "success"
    return "unknown"


def analytics_path_taken(state: AgentState, nodes_executed: list[str]) -> bool:
    intent = state.get("intent", "analytics")
    if intent != "analytics":
        return False
    return "execute_mcp" in nodes_executed or bool(state.get("sql_draft"))


def build_turn_metadata(
    state: AgentState,
    *,
    timings: TurnTimings,
    turn_ctx: TurnContext | None,
    max_sql_retries: int,
) -> dict[str, Any]:
    raw = state.get("raw_result") or {}
    row_count = raw.get("row_count") if isinstance(raw, dict) else None
    retry_count = int(state.get("retry_count", 0))
    db_error = state.get("db_error")
    nodes = list(turn_ctx.nodes_executed) if turn_ctx else []
    mcp_calls = turn_ctx.mcp_tool_calls if turn_ctx else 0
    execute_attempts = turn_ctx.execute_mcp_runs if turn_ctx else 0

    return {
        "intent": state.get("intent", "analytics"),
        "outcome": derive_outcome(state),
        "retry_count": retry_count,
        "max_retries_hit": bool(db_error and retry_count >= max_sql_retries),
        "mcp_tool_calls": mcp_calls,
        "execute_mcp_attempts": execute_attempts,
        "row_count": row_count,
        "total_latency_ms": round(timings.total_ms, 2),
        "analytics_path_taken": analytics_path_taken(state, nodes),
        "db_error_type": state.get("error_type"),
        "nodes_executed": nodes,
    }
