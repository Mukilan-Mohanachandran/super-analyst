"""Tests for planner response parsing."""

from super_analyst.nodes.planner import parse_planner_response
from super_analyst.prompts.planner import PLANNER_SYSTEM


def test_parse_conversational_intent():
    content = '{"intent": "conversational", "plan": "Greet user", "needs_schema": false}'
    result = parse_planner_response(content, has_cached_schema=False)
    assert result["intent"] == "conversational"
    assert result["needs_schema"] is False


def test_parse_meta_intent():
    content = '{"intent": "meta", "plan": "Explain tools", "needs_schema": false}'
    result = parse_planner_response(content, has_cached_schema=True)
    assert result["intent"] == "meta"
    assert result["needs_schema"] is False


def test_parse_off_scope_intent():
    content = '{"intent": "off_scope", "plan": "Decline poem request", "needs_schema": false}'
    result = parse_planner_response(content, has_cached_schema=False)
    assert result["intent"] == "off_scope"
    assert result["needs_schema"] is False


def test_parse_analytics_intent():
    content = '{"intent": "analytics", "plan": "Count rows", "needs_schema": true}'
    result = parse_planner_response(content, has_cached_schema=False)
    assert result["intent"] == "analytics"
    assert result["needs_schema"] is True


def test_planner_system_includes_intent_field():
    text = PLANNER_SYSTEM.format(has_cached_schema="no")
    assert '"intent"' in text
