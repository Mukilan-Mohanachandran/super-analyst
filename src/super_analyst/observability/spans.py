"""Langfuse / OpenInference span helpers."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from typing import Any, TypeVar

from super_analyst.observability.bootstrap import is_observability_enabled
from super_analyst.observability.context import (
    record_execute_mcp_run,
    record_mcp_call,
    record_node,
    start_turn_context,
)
from super_analyst.observability.metadata import TurnTimings, build_turn_metadata
from super_analyst.observability.redact import (
    redact_user_query,
    summarize_mcp_arguments,
    summarize_mcp_result,
    summarize_raw_result,
    summarize_sql_draft,
)
from super_analyst.observability.scores import emit_turn_scores
from super_analyst.state import AgentState

F = TypeVar("F", bound=Callable[..., Any])


def _node_output_summary(name: str, update: dict[str, Any]) -> dict[str, Any]:
    if name == "planner":
        return {
            "intent": update.get("intent"),
            "needs_schema": update.get("needs_schema"),
            "plan": str(update.get("plan", ""))[:300],
        }
    if name == "generate_sql":
        return {"sql_preview": summarize_sql_draft(str(update.get("sql_draft", "")))}
    if name == "execute_mcp":
        raw = update.get("raw_result")
        if isinstance(raw, dict):
            return summarize_mcp_result("execute_sql", raw)
        return {
            "db_error": str(update.get("db_error", ""))[:300],
            "error_type": update.get("error_type"),
        }
    if name == "format_response":
        return {"final_response_preview": str(update.get("final_response", ""))[:300]}
    if name == "chat_response":
        return {"final_response_preview": str(update.get("final_response", ""))[:300]}
    if name == "schema_discovery":
        ctx = str(update.get("schema_context", ""))
        return {"schema_context_chars": len(ctx)}
    return {}


def trace_node(name: str, node_fn: F) -> F:
    """Wrap a LangGraph node with a Langfuse chain observation."""

    async def wrapper(state: AgentState) -> dict[str, Any]:
        if not is_observability_enabled():
            return await node_fn(state)

        from langfuse import get_client

        client = get_client()
        record_node(name)
        if name == "execute_mcp":
            record_execute_mcp_run()

        started = time.perf_counter()
        with client.start_as_current_observation(
            name=name,
            as_type="chain",
            input={"user_query": redact_user_query(state.get("user_query", ""))},
        ) as span:
            result = await node_fn(state)
            duration_ms = (time.perf_counter() - started) * 1000
            span.update(
                output=_node_output_summary(name, result),
                metadata={"duration_ms": round(duration_ms, 2)},
            )
            if name == "format_response" and result.get("final_response"):
                span.update(
                    input={
                        "user_query": redact_user_query(state.get("user_query", "")),
                        "raw_result": summarize_raw_result(state.get("raw_result")),
                    },
                    output={"final_response": str(result.get("final_response", ""))[:2000]},
                )
            if name == "execute_mcp":
                span.update(
                    input={
                        "user_query": redact_user_query(state.get("user_query", "")),
                        "sql_draft": summarize_sql_draft(str(state.get("sql_draft", ""))),
                    },
                )
            return result

    return wrapper  # type: ignore[return-value]


class McpCallTrace:
    """Handle attached to trace_mcp_call for recording tool results."""

    def __init__(self, span: Any | None, name: str, started: float) -> None:
        self._span = span
        self._name = name
        self._started = started
        self._closed = False

    def succeed(self, result: Any) -> None:
        if self._closed or self._span is None:
            return
        duration_ms = (time.perf_counter() - self._started) * 1000
        self._span.update(
            output=summarize_mcp_result(self._name, result),
            metadata={"duration_ms": round(duration_ms, 2)},
        )
        self._closed = True

    def fail(self, exc: Exception) -> None:
        if self._closed or self._span is None:
            return
        from super_analyst.mcp.tools import McpToolError

        error_type = exc.error_type if isinstance(exc, McpToolError) else "other"
        self._span.update(
            level="ERROR",
            status_message=str(exc)[:500],
            output=summarize_mcp_result(self._name, None, error_type=error_type),
        )
        self._closed = True


@asynccontextmanager
async def trace_mcp_call(
    name: str,
    arguments: dict[str, Any] | None,
) -> AsyncIterator[McpCallTrace]:
    if not is_observability_enabled():
        yield McpCallTrace(span=None, name=name, started=time.perf_counter())  # noqa: SIM115
        return

    from langfuse import get_client

    client = get_client()
    record_mcp_call()
    started = time.perf_counter()
    tool_input = summarize_mcp_arguments(name, arguments)

    with client.start_as_current_observation(
        name=name,
        as_type="tool",
        input=tool_input,
    ) as span:
        trace = McpCallTrace(span=span, name=name, started=started)
        try:
            yield trace
        except Exception as exc:
            trace.fail(exc)
            raise


@asynccontextmanager
async def trace_turn(
    user_query: str,
    *,
    session_id: str,
    max_sql_retries: int,
) -> AsyncIterator[dict[str, Any]]:
    """Root agent observation for one user turn."""
    turn_ctx = start_turn_context()
    started = time.perf_counter()
    holder: dict[str, Any] = {"trace_id": None, "metadata": {}}

    if not is_observability_enabled():
        yield holder
        return

    from langfuse import get_client, propagate_attributes

    client = get_client()
    with propagate_attributes(
        session_id=session_id,
        tags=["super-analyst"],
        trace_name="super-analyst-turn",
    ):
        with client.start_as_current_observation(
            name="super-analyst-turn",
            as_type="agent",
            input={"user_query": redact_user_query(user_query)},
        ) as agent_span:
            turn_ctx.trace_id = agent_span.trace_id
            holder["trace_id"] = agent_span.trace_id
            try:
                yield holder
            finally:
                final_state: AgentState = holder.get("final_state") or {}
                timings = TurnTimings(total_ms=(time.perf_counter() - started) * 1000)
                metadata = build_turn_metadata(
                    final_state,
                    timings=timings,
                    turn_ctx=turn_ctx,
                    max_sql_retries=max_sql_retries,
                )
                holder["metadata"] = metadata
                agent_span.update(
                    output={
                        "final_response": str(final_state.get("final_response", ""))[:2000],
                        "intent": final_state.get("intent"),
                    },
                    metadata=metadata,
                )
                emit_turn_scores(
                    client,
                    trace_id=agent_span.trace_id,
                    metadata=metadata,
                    state=final_state,
                )


def finalize_turn_holder(holder: dict[str, Any], final_state: AgentState) -> None:
    holder["final_state"] = final_state
