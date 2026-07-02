"""Agent runner — opens MCP session and executes the graph."""

from __future__ import annotations

import asyncio

from super_analyst.config import Settings, get_settings
from super_analyst.graph import build_graph
from super_analyst.llm.factory import get_llm
from super_analyst.mcp.client import mcp_session
from super_analyst.mcp.tools import McpTools
from super_analyst.state import AgentState, initial_state


async def run_agent(user_query: str, settings: Settings | None = None) -> AgentState:
    settings = settings or get_settings()
    llm = get_llm(settings)

    async with mcp_session(settings) as session:
        mcp = McpTools(session, settings)
        graph = build_graph(mcp, llm, settings)
        state = initial_state(user_query)

        async with asyncio.timeout(settings.agent_graph_timeout_sec):
            result = await graph.ainvoke(state)

        return result
