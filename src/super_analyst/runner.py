"""Agent runner — opens MCP session and executes the graph."""

from __future__ import annotations

from super_analyst.chat.session import ChatSession
from super_analyst.config import Settings, get_settings
from super_analyst.state import AgentState


async def run_agent(
    user_query: str,
    settings: Settings | None = None,
    *,
    verbose: bool = False,
) -> AgentState:
    settings = settings or get_settings()
    async with ChatSession(settings) as session:
        return await session.run_turn(user_query, verbose=verbose)


async def run_agent_verbose(user_query: str, settings: Settings | None = None) -> AgentState:
    return await run_agent(user_query, settings, verbose=True)


async def run_chat_repl(settings: Settings | None = None, *, quiet: bool = False) -> None:
    """Interactive multi-turn chat REPL."""
    from rich.console import Console
    from rich.markdown import Markdown
    from rich.panel import Panel

    settings = settings or get_settings()
    console = Console()
    stderr = Console(stderr=True)
    verbose = settings.chat_verbose and not quiet

    stderr.print(
        Panel(
            "[bold]Super Analyst Chat[/bold]\n"
            "Commands: /exit /clear /history /steps\n"
            "Memory is in-session only.",
            border_style="green",
        )
    )

    async with ChatSession(settings) as session:
        while True:
            try:
                user_input = console.input("[bold cyan]You:[/bold cyan] ").strip()
            except (EOFError, KeyboardInterrupt):
                stderr.print("\n[dim]Goodbye.[/dim]")
                break

            if not user_input:
                continue

            lowered = user_input.lower()
            if lowered in {"/exit", "/quit", "exit", "quit"}:
                stderr.print("[dim]Goodbye.[/dim]")
                break
            if lowered == "/clear":
                session.clear()
                stderr.print("[dim]Memory and schema cache cleared.[/dim]")
                continue
            if lowered == "/history":
                history = session.format_history()
                console.print(Panel(history, title="Conversation History", border_style="yellow"))
                continue
            if lowered == "/steps":
                verbose = not verbose
                stderr.print(f"[dim]Step display: {'on' if verbose else 'off'}[/dim]")
                continue

            try:
                result = await session.run_turn(user_input, verbose=verbose)
            except TimeoutError:
                stderr.print(
                    "[red]Agent workflow timed out. "
                    "Try a simpler question or increase AGENT_GRAPH_TIMEOUT_SEC.[/red]"
                )
                continue
            except Exception as exc:
                from super_analyst.errors import format_user_error

                stderr.print(f"[red]Error: {format_user_error(exc)}[/red]")
                continue

            answer = result.get("final_response", "No response generated.")
            console.print()
            console.print(Panel(Markdown(answer), title="Assistant", border_style="green"))
            console.print()
