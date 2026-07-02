# Operations

Development and production deployment for **super-analyst v0.1.0**.

## Development setup

Single machine, stdio transport:

```bash
cd super-analyst
uv sync
cp .env.example .env
# Edit .env
uv run super-analyst chat
```

MCP server is spawned automatically as a subprocess. No separate terminal needed.

### Verify

```bash
uv run python scripts/verify_setup.py
uv run pytest tests -v
uv run ruff check src tests
```

---

## Production topology

```mermaid
flowchart TB
    subgraph prod [Production Host]
        Agent[super_analyst CLI or service]
        MCP[psql_mcp sidecar port 8000]
    end
    DB[(PostgreSQL cluster)]
    LLM[OpenAI or Anthropic API]
    Agent -->|streamable-http| MCP
    Agent --> LLM
    MCP --> DB
```

### Step 1: Deploy MCP server

```bash
cd custom-psql-mcp-server
TRANSPORT=streamable-http docker compose --profile full up -d
```

See [psql-mcp operations guide](../../custom-psql-mcp-server/docs/operations.md).

### Step 2: Configure agent

```env
MCP_TRANSPORT=streamable-http
MCP_HTTP_URL=http://localhost:8000/mcp
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
DATABASE_URI=postgresql://mcp_readonly:...@db-host:5432/production
```

Note: `DATABASE_URI` is used by the MCP server container, not super-analyst directly. Ensure the MCP container has the correct `DATABASE_URI` in its environment.

### Step 3: Run agent

```bash
uv run super-analyst "your analytics question"
```

---

## Chat mode in production

`ChatSession` maintains a long-lived MCP HTTP connection for the REPL duration. For scripted/batch use, prefer one-shot mode:

```bash
uv run super-analyst "question 1"
uv run super-analyst "question 2"
```

Each one-shot invocation opens and closes its own MCP session.

---

## Logging and observability

| Layer | Logging |
|-------|---------|
| super-analyst | Rich step panels on stderr; no structured JSON logs in v0.1.0 |
| psql-mcp | Structured `mcp_tool_call` audit logs to stdout |
| LLM providers | Provider dashboards (OpenAI/Anthropic usage pages) |

Enable MCP SQL preview for debugging only:

```env
AUDIT_LOG_SQL=true
LOG_LEVEL=DEBUG
```

(on the MCP server, not super-analyst)

### Future: LangSmith

LangSmith tracing can be enabled via LangChain environment variables when needed. Not configured in v0.1.0.

---

## CI-style checks

```bash
uv sync --dev
uv run pytest tests -v
uv run ruff check src tests
```

42 unit tests cover routing, memory, intent, display, and MCP helpers. No integration tests require a live database in the default suite.

---

## Related

- [configuration.md](configuration.md) — environment variables
- [security.md](security.md) — production checklist
- [troubleshooting.md](troubleshooting.md) — common errors
