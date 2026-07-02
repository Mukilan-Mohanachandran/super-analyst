# Super Analyst

LangGraph agentic RAG over MCP for structured data analysis. Phase 1 connects to your
[custom-psql-mcp-server](https://github.com/) as an MCP client, orchestrating schema
discovery, SQL generation, execution, response formatting, and self-correction on errors
and timeouts.

## Architecture

```
User Query → Planner → Schema Discovery → Generate SQL → Execute (MCP) → Format Response
                              ↑___________________|  (retry on error/timeout)
```

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Running Postgres database (PostGIS optional for spatial queries)
- [custom-psql-mcp-server](C:\Users\mukil\Desktop\custom-psql-mcp-server) sibling project
- OpenAI or Anthropic API key

## Setup

```bash
cd super-analyst
cp .env.example .env
# Edit .env with DATABASE_URI and API keys

uv sync
```

## Run (stdio, development)

Spawns `psql-mcp` as a subprocess automatically:

```bash
uv run super-analyst "How many traffic violations occurred downtown last month?"
```

## Run (streamable-http, production)

Terminal 1 — start MCP server:

```bash
cd ../custom-psql-mcp-server
TRANSPORT=streamable-http docker compose --profile full up
```

Terminal 2 — run agent:

```bash
MCP_TRANSPORT=streamable-http uv run super-analyst "How many violations last month?"
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic` |
| `MCP_TRANSPORT` | `stdio` | `stdio` or `streamable-http` |
| `DATABASE_URI` | — | Postgres connection string (forwarded to MCP) |
| `MCP_SERVER_DIR` | sibling path | Path to custom-psql-mcp-server |
| `MCP_HTTP_URL` | `http://localhost:8000/mcp` | HTTP MCP endpoint |
| `MAX_SQL_RETRIES` | `3` | Self-correction attempts |
| `QUERY_TIMEOUT_SEC` | `30` | Server-side query timeout (forwarded to MCP) |
| `MCP_CALL_TIMEOUT_SEC` | `QUERY_TIMEOUT_SEC + 5` | Client-side MCP call timeout |
| `AGENT_GRAPH_TIMEOUT_SEC` | `120` | Total workflow timeout |

## Query timeout protection

Timeouts are enforced at five layers:

1. **MCP server** — `QUERY_TIMEOUT_SEC` kills long-running SQL
2. **Agent MCP client** — `asyncio.timeout` around every `call_tool`
3. **Self-correction** — timeout errors retry with simplify-query guidance
4. **SQL generation prompt** — proactive LIMIT, date bounds, spatial filters
5. **Graph timeout** — `AGENT_GRAPH_TIMEOUT_SEC` caps total workflow time

## Tests

```bash
uv run pytest tests -v
```

## MCP tools used

| Tool | Purpose |
|------|---------|
| `list_schemas` | Enumerate schemas |
| `list_objects` | List tables/views |
| `get_object_details` | Column metadata |
| `get_table_relationships` | FK graph for JOINs |
| `search_objects` | Fuzzy table search |
| `sample_rows` | Data preview |
| `execute_sql` | Run read-only SELECT |
