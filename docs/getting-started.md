# Getting Started

This guide walks you through installing, configuring, and running **super-analyst v0.1.0**.

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| **Python 3.12+** | Check with `python --version` |
| **[uv](https://docs.astral.sh/uv/)** | Package manager used by this project |
| **custom-psql-mcp-server** | Sibling MCP server project ([getting-started](../../custom-psql-mcp-server/docs/getting-started.md)) |
| **PostgreSQL 12+** | Reachable database (PostGIS optional for spatial queries) |
| **LLM API key** | OpenAI or Anthropic |

> **Tip:** Set up the database and MCP server first using the [psql-mcp getting-started guide](../../custom-psql-mcp-server/docs/getting-started.md).

---

## Step 1: Install

```bash
cd super-analyst
uv sync
```

---

## Step 2: Configure

```bash
cp .env.example .env
```

Minimum required settings:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
DATABASE_URI=postgresql://mcp_readonly:CHANGE_ME@localhost:5432/yourdb
MCP_SERVER_DIR=C:\Users\mukil\Desktop\custom-psql-mcp-server
```

> **Cost note:** OpenAI API requires prepaid credits. Use `gpt-4o-mini` for development. See [configuration.md](configuration.md#llm-providers).

On Windows, use a full path for `MCP_SERVER_DIR`. On Linux/macOS:

```env
MCP_SERVER_DIR=/path/to/custom-psql-mcp-server
```

# Langfuse observability (optional)

Tracing is **disabled by default**. To send traces to [Langfuse](https://langfuse.com) (cloud or self-hosted):

```env
LANGFUSE_ENABLED=true
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=http://localhost:3000
```

`LANGFUSE_ENABLED=true` is required — keys alone are not enough. See [observability.md](observability.md) for full setup.

See [configuration.md](configuration.md) for all options.

---

## Step 3: Verify setup

```bash
uv run python scripts/verify_setup.py
uv run pytest tests -v
```

Expected: all checks pass and 60 tests green.

---

## Step 4: First one-shot query

```bash
uv run super-analyst "How many rows are in violation_master?"
```

With step visibility:

```bash
uv run super-analyst -v "How many rows are in violation_master?"
```

---

## Step 5: First chat session

```bash
uv run super-analyst chat
```

Try a data question, then a follow-up. Use `/history` to see memory, `/exit` to quit.

See [chat-interface.md](chat-interface.md) for REPL commands.

---

## Next steps

| Goal | Document |
|------|----------|
| Understand the architecture | [architecture.md](architecture.md) |
| Tune environment variables | [configuration.md](configuration.md) |
| Enable Langfuse tracing | [observability.md](observability.md) |
| Deploy for production | [operations.md](operations.md) |
| Fix errors | [troubleshooting.md](troubleshooting.md) |
