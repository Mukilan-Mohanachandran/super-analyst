"""Rich terminal display for LangGraph step progress."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.text import Text


def format_step(node: str, update: dict[str, Any]) -> str:
    """Format a single node update for display (testable without Rich)."""
    if node == "planner":
        plan = update.get("plan", "")
        needs = update.get("needs_schema", True)
        intent = update.get("intent", "analytics")
        if intent in ("conversational", "meta", "off_scope"):
            schema_note = f"intent={intent} (fast path, no SQL)"
        else:
            schema_note = "needs schema discovery" if needs else "using cached schema"
        return f"Intent: {intent}\nPlan: {plan}\nSchema: {schema_note}"

    if node == "schema_discovery":
        ctx = update.get("schema_context", "")
        table_hits = ctx.count("details_") if ctx else 0
        return f"Discovered schema context ({table_hits} table(s) inspected)"

    if node == "generate_sql":
        sql = update.get("sql_draft", "")
        preview = sql[:300] + ("..." if len(sql) > 300 else "")
        return f"Generated SQL:\n{preview}"

    if node == "execute_mcp":
        if update.get("db_error"):
            attempt = update.get("retry_count", 1)
            return f"Query failed (attempt {attempt}): {update['db_error']}"
        raw = update.get("raw_result") or {}
        rows = raw.get("row_count", 0)
        ms = raw.get("execution_ms", "?")
        return f"Query succeeded: {rows} row(s) in {ms}ms"

    if node == "format_response":
        response = update.get("final_response", "")
        preview = response[:200] + ("..." if len(response) > 200 else "")
        return f"Answer ready:\n{preview}"

    if node == "chat_response":
        response = update.get("final_response", "")
        preview = response[:200] + ("..." if len(response) > 200 else "")
        return f"Reply ready:\n{preview}"

    return str(update)


class StepDisplay:
    """Live Rich panel that updates as graph nodes complete."""

    def __init__(self, console: Console | None = None) -> None:
        self.console = console or Console(stderr=True)
        self._live: Live | None = None
        self.completed: list[tuple[str, str]] = []

    @contextmanager
    def track(self) -> Iterator[StepDisplay]:
        with Live(
            Panel("Starting...", title="super-analyst", border_style="blue"),
            console=self.console,
            refresh_per_second=8,
            transient=False,
        ) as live:
            self._live = live
            try:
                yield self
            finally:
                self._live = None

    def on_step(self, chunk: dict[str, Any]) -> None:
        for node, update in chunk.items():
            text = format_step(node, update)
            self.completed.append((node, text))
            body = Text()
            for i, (n, t) in enumerate(self.completed):
                if i > 0:
                    body.append("\n\n")
                body.append(f"[bold cyan]{n}[/bold cyan]\n")
                body.append(t)
            if self._live is not None:
                self._live.update(Panel(body, title="super-analyst", border_style="blue"))

    def print_summary(self) -> None:
        """Print a compact step log after the turn completes."""
        if not self.completed:
            return
        for node, text in self.completed:
            first_line = text.split("\n", 1)[0]
            self.console.print(f"  [dim]\\[{node}][/dim] {first_line}")
