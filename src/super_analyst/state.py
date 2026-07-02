"""LangGraph agent state definition."""

from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    user_query: str
    chat_history: str
    intent: str
    plan: str
    needs_schema: bool
    schema_context: str
    sql_draft: str
    db_error: str | None
    error_type: str | None
    raw_result: dict[str, Any] | None
    final_response: str
    retry_count: int
    messages: Annotated[list, add_messages]


def initial_state(user_query: str) -> AgentState:
    return {
        "user_query": user_query,
        "chat_history": "(no prior conversation)",
        "intent": "analytics",
        "plan": "",
        "needs_schema": True,
        "schema_context": "",
        "sql_draft": "",
        "db_error": None,
        "error_type": None,
        "raw_result": None,
        "final_response": "",
        "retry_count": 0,
        "messages": [],
    }
