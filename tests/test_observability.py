"""Tests for observability metadata and redaction."""

from super_analyst.observability.context import TurnContext
from super_analyst.observability.metadata import (
    TurnTimings,
    analytics_path_taken,
    build_turn_metadata,
    derive_outcome,
)
from super_analyst.observability.redact import (
    redact_sql,
    redact_user_query,
    summarize_mcp_arguments,
    truncate_text,
)
from super_analyst.state import initial_state


def test_truncate_text():
    assert truncate_text("hello", 10) == "hello"
    assert truncate_text("x" * 20, 10) == "xxxxxxx..."


def test_redact_sql_truncates_long_query():
    sql = "SELECT " + "a" * 3000
    assert len(redact_sql(sql)) <= 2000


def test_summarize_execute_sql_arguments():
    summary = summarize_mcp_arguments("execute_sql", {"sql": "SELECT 1"})
    assert summary["sql"] == "SELECT 1"


def test_redact_user_query():
    assert redact_user_query("  hi  ") == "hi"


def test_derive_outcome_success():
    state = initial_state("count rows")
    state["raw_result"] = {"row_count": 1}
    state["final_response"] = "1 row"
    assert derive_outcome(state) == "success"


def test_derive_outcome_db_error():
    state = initial_state("count rows")
    state["db_error"] = "column missing"
    state["error_type"] = "column_error"
    assert derive_outcome(state) == "db_error"


def test_derive_outcome_off_scope():
    state = initial_state("poem")
    state["intent"] = "off_scope"
    assert derive_outcome(state) == "off_scope"


def test_analytics_path_taken():
    state = initial_state("count")
    state["intent"] = "analytics"
    assert analytics_path_taken(state, ["planner", "execute_mcp"]) is True
    assert analytics_path_taken(state, ["planner", "chat_response"]) is False


def test_build_turn_metadata():
    state = initial_state("count violations")
    state["intent"] = "analytics"
    state["retry_count"] = 2
    state["raw_result"] = {"row_count": 5}
    state["final_response"] = "Five violations"
    turn_ctx = TurnContext(mcp_tool_calls=3, execute_mcp_runs=2, nodes_executed=["planner", "execute_mcp"])
    metadata = build_turn_metadata(
        state,
        timings=TurnTimings(total_ms=1500.5),
        turn_ctx=turn_ctx,
        max_sql_retries=3,
    )
    assert metadata["retry_count"] == 2
    assert metadata["mcp_tool_calls"] == 3
    assert metadata["execute_mcp_attempts"] == 2
    assert metadata["row_count"] == 5
    assert metadata["analytics_path_taken"] is True
    assert metadata["total_latency_ms"] == 1500.5
