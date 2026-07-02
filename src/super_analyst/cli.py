"""CLI entrypoint for super-analyst."""

from __future__ import annotations

import argparse
import asyncio
import sys

from dotenv import load_dotenv

from super_analyst.errors import format_user_error
from super_analyst.runner import run_agent


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Super Analyst — LangGraph agentic RAG over MCP"
    )
    parser.add_argument("query", nargs="?", help="Natural language data question")
    parser.add_argument(
        "--query", "-q", dest="query_flag", help="Natural language data question"
    )
    args = parser.parse_args()

    query = args.query or args.query_flag
    if not query:
        parser.print_help()
        sys.exit(1)

    try:
        result = asyncio.run(run_agent(query))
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
