"""Long-lived chat session with MCP, memory, and streaming progress."""

from __future__ import annotations

import asyncio
from types import TracebackType
from typing import Any, Self

from langchain_core.language_models.chat_models import BaseChatModel

from super_analyst.chat.display import StepDisplay
from super_analyst.chat.memory import ChatTurn, append_turn, format_history, turns_to_messages
from super_analyst.config import Settings, get_settings
from super_analyst.graph import build_graph
from super_analyst.llm.factory import get_llm
from super_analyst.mcp.client import mcp_session
from super_analyst.mcp.tools import McpTools
from super_analyst.observability.bootstrap import flush_observability
from super_analyst.observability.run_config import build_run_config, get_session_id
from super_analyst.observability.spans import finalize_turn_holder, trace_turn
from super_analyst.state import AgentState, initial_state


class ChatSession:
    """Async context manager holding MCP connection and in-session memory."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.history: list[ChatTurn] = []
        self.schema_context: str = ""
        self._llm: BaseChatModel | None = None
        self._mcp: McpTools | None = None
        self._graph: Any = None
        self._session_cm: Any = None
        self._session: Any = None
        self._observability_session_id = get_session_id(self.settings.observability_session_id)

    async def __aenter__(self) -> Self:
        self._llm = get_llm(self.settings)
        self._session_cm = mcp_session(self.settings)
        self._session = await self._session_cm.__aenter__()
        self._mcp = McpTools(self._session, self.settings)
        self._graph = build_graph(self._mcp, self._llm, self.settings)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._session_cm is not None:
            await self._session_cm.__aexit__(exc_type, exc, tb)
        flush_observability()

    def clear(self) -> None:
        self.history.clear()
        self.schema_context = ""

    def format_history(self) -> str:
        return format_history(self.history, max_turns=self.settings.chat_history_max_turns)

    async def run_turn(self, user_query: str, *, verbose: bool = True) -> AgentState:
        if self._graph is None or self._mcp is None:
            raise RuntimeError("ChatSession is not started; use 'async with ChatSession()'")

        state: AgentState = initial_state(user_query)
        state["chat_history"] = self.format_history()
        state["messages"] = turns_to_messages(self.history)
        if self.schema_context:
            state["schema_context"] = self.schema_context

        display = StepDisplay()
        final_state: AgentState = dict(state)
        run_config = build_run_config(self._observability_session_id)

        async with trace_turn(
            user_query,
            session_id=self._observability_session_id,
            max_sql_retries=self.settings.max_sql_retries,
        ) as turn_holder:
            async with asyncio.timeout(self.settings.agent_graph_timeout_sec):
                if verbose:
                    with display.track():
                        async for chunk in self._graph.astream(
                            state,
                            config=run_config,
                            stream_mode="updates",
                        ):
                            display.on_step(chunk)
                            final_state = self._merge_state(final_state, chunk)
                else:
                    async for chunk in self._graph.astream(
                        state,
                        config=run_config,
                        stream_mode="updates",
                    ):
                        final_state = self._merge_state(final_state, chunk)

            finalize_turn_holder(turn_holder, final_state)

        if final_state.get("schema_context"):
            self.schema_context = final_state["schema_context"]

        response = final_state.get("final_response", "")
        if response:
            self.history = append_turn(
                self.history,
                user_query=user_query,
                assistant_response=response,
                sql=final_state.get("sql_draft"),
                max_turns=self.settings.chat_history_max_turns,
            )

        return final_state

    @staticmethod
    def _merge_state(current: AgentState, chunk: dict[str, Any]) -> AgentState:
        merged: AgentState = dict(current)
        for _node, update in chunk.items():
            if isinstance(update, dict):
                merged.update(update)
        return merged
