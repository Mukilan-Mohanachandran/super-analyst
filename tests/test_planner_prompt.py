"""Tests for planner prompt formatting."""

from super_analyst.prompts.planner import PLANNER_SYSTEM, PLANNER_USER


def test_planner_system_format_with_cached_schema():
    text = PLANNER_SYSTEM.format(has_cached_schema="yes")
    assert "Cached schema available: yes" in text
    assert '"plan":' in text
    assert "{has_cached_schema}" not in text


def test_planner_user_format():
    text = PLANNER_USER.format(
        chat_history="User: hello",
        user_query="count violations",
    )
    assert "User: hello" in text
    assert "count violations" in text
