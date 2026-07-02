"""Per-turn observability context (counters, trace ids)."""

from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass, field


@dataclass
class TurnContext:
    mcp_tool_calls: int = 0
    execute_mcp_runs: int = 0
    nodes_executed: list[str] = field(default_factory=list)
    trace_id: str | None = None


_turn_context: ContextVar[TurnContext | None] = ContextVar("obs_turn_context", default=None)


def start_turn_context() -> TurnContext:
    ctx = TurnContext()
    _turn_context.set(ctx)
    return ctx


def get_turn_context() -> TurnContext | None:
    return _turn_context.get()


def record_mcp_call() -> None:
    ctx = get_turn_context()
    if ctx is not None:
        ctx.mcp_tool_calls += 1


def record_execute_mcp_run() -> None:
    ctx = get_turn_context()
    if ctx is not None:
        ctx.execute_mcp_runs += 1


def record_node(name: str) -> None:
    ctx = get_turn_context()
    if ctx is not None and name not in ctx.nodes_executed:
        ctx.nodes_executed.append(name)
