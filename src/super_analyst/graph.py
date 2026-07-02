"""LangGraph workflow definition with self-correction routing."""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.graph import END, START, StateGraph

from super_analyst.config import Settings, get_settings
from super_analyst.mcp.tools import McpTools
from super_analyst.nodes.chat_response import create_chat_response_node
from super_analyst.nodes.execute_mcp import create_execute_mcp_node
from super_analyst.nodes.format_response import create_format_response_node
from super_analyst.nodes.generate_sql import create_generate_sql_node
from super_analyst.nodes.planner import create_planner_node
from super_analyst.nodes.schema_discovery import create_schema_discovery_node
from super_analyst.observability.spans import trace_node
from super_analyst.state import AgentState


def route_after_planner(state: AgentState) -> str:
    if state.get("intent") in ("conversational", "meta", "off_scope"):
        return "chat_response"
    if state.get("needs_schema", True):
        return "schema_discovery"
    return "generate_sql"


def route_after_execute(state: AgentState, settings: Settings | None = None) -> str:
    settings = settings or get_settings()
    if state.get("db_error") and state.get("retry_count", 0) < settings.max_sql_retries:
        return "generate_sql"
    return "format_response"


def build_graph(
    mcp: McpTools,
    llm: BaseChatModel,
    settings: Settings | None = None,
):
    settings = settings or get_settings()

    graph = StateGraph(AgentState)
    graph.add_node("planner", trace_node("planner", create_planner_node(llm)))
    graph.add_node("chat_response", trace_node("chat_response", create_chat_response_node(llm)))
    graph.add_node("schema_discovery", trace_node("schema_discovery", create_schema_discovery_node(mcp)))
    graph.add_node("generate_sql", trace_node("generate_sql", create_generate_sql_node(llm)))
    graph.add_node("execute_mcp", trace_node("execute_mcp", create_execute_mcp_node(mcp)))
    graph.add_node("format_response", trace_node("format_response", create_format_response_node(llm)))

    graph.add_edge(START, "planner")
    graph.add_conditional_edges("planner", route_after_planner)
    graph.add_edge("chat_response", END)
    graph.add_edge("schema_discovery", "generate_sql")
    graph.add_edge("generate_sql", "execute_mcp")
    graph.add_conditional_edges(
        "execute_mcp",
        lambda state: route_after_execute(state, settings),
    )
    graph.add_edge("format_response", END)

    return graph.compile()
