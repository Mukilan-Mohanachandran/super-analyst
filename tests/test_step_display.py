"""Tests for step display formatting."""

from super_analyst.chat.display import format_step


def test_format_planner_step():
    text = format_step("planner", {"plan": "Count violations", "needs_schema": True})
    assert "Count violations" in text
    assert "needs schema discovery" in text


def test_format_planner_cached_schema():
    text = format_step("planner", {"plan": "Follow up", "needs_schema": False})
    assert "using cached schema" in text


def test_format_generate_sql():
    text = format_step("generate_sql", {"sql_draft": "SELECT 1"})
    assert "SELECT 1" in text


def test_format_execute_mcp_success():
    text = format_step(
        "execute_mcp",
        {"raw_result": {"row_count": 5, "execution_ms": 12}},
    )
    assert "5 row(s)" in text


def test_format_execute_mcp_error():
    text = format_step(
        "execute_mcp",
        {"db_error": "timeout", "retry_count": 2},
    )
    assert "attempt 2" in text


def test_format_chat_response():
    text = format_step("chat_response", {"final_response": "Hello! Ask me a data question."})
    assert "Reply ready" in text
    assert "Hello!" in text


def test_format_planner_conversational_intent():
    text = format_step(
        "planner",
        {"plan": "Greet", "intent": "conversational", "needs_schema": False},
    )
    assert "fast path" in text
    assert "conversational" in text


def test_format_planner_off_scope_intent():
    text = format_step(
        "planner",
        {"plan": "Decline poem", "intent": "off_scope", "needs_schema": False},
    )
    assert "fast path" in text
    assert "off_scope" in text
