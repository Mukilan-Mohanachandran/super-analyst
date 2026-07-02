"""CLI entrypoint for super-analyst."""

from __future__ import annotations

import argparse
import asyncio
import sys

from dotenv import load_dotenv

from super_analyst.errors import format_user_error


def main() -> None:
    load_dotenv()
    from super_analyst.observability import init_observability

    init_observability()
    from super_analyst.runner import run_agent, run_chat_repl

    parser = argparse.ArgumentParser(
        description="Super Analyst — LangGraph agentic RAG over MCP"
    )
    subparsers = parser.add_subparsers(dest="command")

    chat_parser = subparsers.add_parser("chat", help="Start interactive chat REPL")
    chat_parser.add_argument(
        "--quiet",
        action="store_true",
        help="Hide step progress panels in chat mode",
    )

    parser.add_argument("query", nargs="?", help="Natural language data question")
    parser.add_argument(
        "--query", "-q", dest="query_flag", help="Natural language data question"
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show graph step progress (Rich UI)",
    )

    args = parser.parse_args()

    if args.command == "chat":
        try:
            asyncio.run(run_chat_repl(quiet=args.quiet))
        except KeyboardInterrupt:
            print("\nGoodbye.")
        return

    query = args.query or args.query_flag
    if not query:
        try:
            asyncio.run(run_chat_repl())
        except KeyboardInterrupt:
            print("\nGoodbye.")
        return

    try:
        result = asyncio.run(run_agent(query, verbose=args.verbose))
    except TimeoutError:
        print("Agent workflow timed out. Try a simpler question or increase AGENT_GRAPH_TIMEOUT_SEC.")
        sys.exit(2)
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {format_user_error(exc)}")
        sys.exit(1)

    print(result.get("final_response", "No response generated."))


if __name__ == "__main__":
    main()
