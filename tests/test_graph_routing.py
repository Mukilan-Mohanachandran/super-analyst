"""Tests for graph retry routing."""

from super_analyst.config import Settings
from super_analyst.graph import route_after_execute, route_after_planner
from super_analyst.state import initial_state


def test_route_after_planner_needs_schema():
    state = initial_state("count violations")
    state["intent"] = "analytics"
    state["needs_schema"] = True
    assert route_after_planner(state) == "schema_discovery"


def test_route_after_planner_skip_schema():
    state = initial_state("count violations")
    state["intent"] = "analytics"
    state["needs_schema"] = False
    assert route_after_planner(state) == "generate_sql"


def test_route_after_planner_conversational():
    state = initial_state("hey how are you")
    state["intent"] = "conversational"
    assert route_after_planner(state) == "chat_response"


def test_route_after_planner_meta():
    state = initial_state("what tools do you have?")
    state["intent"] = "meta"
    assert route_after_planner(state) == "chat_response"


def test_route_after_planner_off_scope():
    state = initial_state("tell me a poem")
    state["intent"] = "off_scope"
    assert route_after_planner(state) == "chat_response"


def test_route_after_execute_retries_on_column_error():
    settings = Settings(max_sql_retries=3)
    state = initial_state("test")
    state["db_error"] = 'column "foo" does not exist'
    state["error_type"] = "column_error"
    state["retry_count"] = 1
    assert route_after_execute(state, settings) == "generate_sql"


def test_route_after_execute_retries_on_timeout():
    settings = Settings(max_sql_retries=3)
    state = initial_state("test")
    state["db_error"] = "Query execution timed out after 30 seconds"
    state["error_type"] = "timeout"
    state["retry_count"] = 2
    assert route_after_execute(state, settings) == "generate_sql"


def test_route_after_execute_stops_at_max_retries():
    settings = Settings(max_sql_retries=3)
    state = initial_state("test")
    state["db_error"] = "some error"
    state["retry_count"] = 3
    assert route_after_execute(state, settings) == "format_response"


def test_route_after_execute_success():
    settings = Settings(max_sql_retries=3)
    state = initial_state("test")
    state["db_error"] = None
    state["retry_count"] = 0
    assert route_after_execute(state, settings) == "format_response"
