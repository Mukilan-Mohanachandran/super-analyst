"""Exception formatting helpers."""

from __future__ import annotations


def unwrap_exception(exc: BaseException) -> BaseException:
    """Return the root cause from nested ExceptionGroups."""
    if isinstance(exc, BaseExceptionGroup):
        if len(exc.exceptions) == 1:
            return unwrap_exception(exc.exceptions[0])
        for sub in exc.exceptions:
            leaf = unwrap_exception(sub)
            if not isinstance(leaf, BaseExceptionGroup):
                return leaf
        return exc.exceptions[0]
    if exc.__cause__ is not None and str(exc) == "unhandled errors in a TaskGroup (1 sub-exception)":
        return unwrap_exception(exc.__cause__)
    return exc


def format_user_error(exc: BaseException) -> str:
    """Format an exception for CLI display."""
    root = unwrap_exception(exc)
    message = str(root).strip() or type(root).__name__
    name = type(root).__name__

    lowered = message.lower()
    if name in {"RateLimitError", "APIStatusError"} or "insufficient_quota" in lowered:
        return (
            "OpenAI API quota exceeded. Check billing at https://platform.openai.com/account/billing "
            f"or switch to Anthropic with LLM_PROVIDER=anthropic.\n\nDetails: {message}"
        )
    if "connection refused" in lowered or "connect error" in lowered:
        return (
            "Could not connect to the MCP server. For stdio mode, ensure MCP_SERVER_DIR and "
            "DATABASE_URI are set. For HTTP mode, start psql-mcp with TRANSPORT=streamable-http.\n\n"
            f"Details: {message}"
        )
    if "database_uri" in lowered or "database_url" in lowered:
        return (
            "Database connection is not configured. Set DATABASE_URI in your .env file.\n\n"
            f"Details: {message}"
        )
    if isinstance(root, BaseExceptionGroup):
        lines = [f"{type(root).__name__}: {root}"]
        for sub in root.exceptions:
            lines.append(f"  - {format_user_error(sub)}")
        return "\n".join(lines)

    return f"{name}: {message}"
