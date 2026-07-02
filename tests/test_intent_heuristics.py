"""Tests for intent heuristic overrides."""

from super_analyst.nodes.intent_heuristics import (
    looks_like_analytics_query,
    refine_intent,
)


def test_list_tables_is_analytics():
    assert looks_like_analytics_query("give me all available table names")


def test_meta_tools_not_analytics():
    assert not looks_like_analytics_query("what tools do you have")


def test_refine_overrides_meta_for_table_list():
    result = refine_intent(
        "give me all available table names",
        "(no prior conversation)",
        {"intent": "meta", "plan": "wrong", "needs_schema": False},
        has_cached_schema=False,
    )
    assert result["intent"] == "analytics"
    assert result["needs_schema"] is True


def test_refine_followup_after_table_request():
    history = "User: give me all available table names\nAssistant: One moment please."
    result = refine_intent(
        "did you retrieve that?",
        history,
        {"intent": "meta", "plan": "wrong", "needs_schema": False},
        has_cached_schema=False,
    )
    assert result["intent"] == "analytics"


def test_refine_keeps_true_meta():
    result = refine_intent(
        "what tools do you have?",
        "(no prior conversation)",
        {"intent": "meta", "plan": "explain", "needs_schema": False},
        has_cached_schema=False,
    )
    assert result["intent"] == "meta"
