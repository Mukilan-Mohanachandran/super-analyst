# Configuration

Environment variables and runtime options for **super-analyst v0.1.0**.

All settings load from `.env` via pydantic-settings (`src/super_analyst/config.py`).

---

## LLM providers

### OpenAI (default)

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

### Anthropic

```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-sonnet-4-20250514
```

| Model tier | Recommendation |
|------------|----------------|
| Development | `gpt-4o-mini` (cost-effective) |
| Production quality | `gpt-4o` or Claude Sonnet |

> OpenAI API requires prepaid credits. There is no permanent free tier for `gpt-4o` / `gpt-4o-mini`.

---

## MCP connection

### stdio (development)

Spawns `psql-mcp` as a subprocess:

```env
MCP_TRANSPORT=stdio
MCP_SERVER_DIR=C:\Users\mukil\Desktop\custom-psql-mcp-server
DATABASE_URI=postgresql://mcp_readonly:CHANGE_ME@host:5432/db
ALLOWED_SCHEMAS=public
ACCESS_MODE=restricted
```

`DATABASE_URI`, `ALLOWED_SCHEMAS`, `ACCESS_MODE`, and `QUERY_TIMEOUT_SEC` are forwarded to the MCP subprocess.

### streamable-http (production)

Connect to a running MCP server:

```env
MCP_TRANSPORT=streamable-http
MCP_HTTP_URL=http://localhost:8000/mcp
```

See [operations.md](operations.md) for deployment topology.

---

## Complete environment reference

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic` |
| `OPENAI_API_KEY` | — | Required when `LLM_PROVIDER=openai` |
| `ANTHROPIC_API_KEY` | — | Required when `LLM_PROVIDER=anthropic` |
| `OPENAI_MODEL` | `gpt-4o` | OpenAI model name |
| `ANTHROPIC_MODEL` | `claude-sonnet-4-20250514` | Anthropic model name |
| `MCP_TRANSPORT` | `stdio` | `stdio` or `streamable-http` |
| `DATABASE_URI` | — | Postgres connection (forwarded to MCP subprocess) |
| `MCP_SERVER_DIR` | sibling path | Path to custom-psql-mcp-server (stdio only) |
| `MCP_HTTP_URL` | `http://localhost:8000/mcp` | HTTP MCP endpoint |
| `ALLOWED_SCHEMAS` | `public` | Forwarded to MCP |
| `ACCESS_MODE` | `restricted` | Forwarded to MCP (`restricted` recommended) |
| `MAX_SQL_RETRIES` | `3` | Self-correction attempts on SQL errors |
| `QUERY_TIMEOUT_SEC` | `30` | Server-side query timeout (forwarded to MCP) |
| `MCP_CALL_TIMEOUT_SEC` | `QUERY_TIMEOUT_SEC + 5` | Client-side MCP call timeout |
| `AGENT_GRAPH_TIMEOUT_SEC` | `120` | Total workflow time cap |
| `CHAT_HISTORY_MAX_TURNS` | `10` | In-session memory cap |
| `CHAT_VERBOSE` | `true` | Show Rich step panels in chat mode |
| `LANGFUSE_ENABLED` | `false` | Enable Langfuse tracing |
| `LANGFUSE_PUBLIC_KEY` | — | Langfuse public API key |
| `LANGFUSE_SECRET_KEY` | — | Langfuse secret API key |
| `LANGFUSE_BASE_URL` | `https://cloud.langfuse.com` | Langfuse API URL |
| `LANGFUSE_RELEASE` | `0.1.0` | Release label on traces |
| `OBSERVABILITY_SAMPLE_RATE` | `1.0` | Trace sampling (0.0–1.0) |
| `OBSERVABILITY_SESSION_ID` | auto UUID | Langfuse session ID for REPL grouping |

See [observability.md](observability.md) for setup and dashboard guidance.

---

## Timeout tuning

| Symptom | Adjustment |
|---------|------------|
| Queries timeout at 30s on large tables | Optimize SQL first; then raise `QUERY_TIMEOUT_SEC` to 60 |
| MCP client times out before server | Raise `MCP_CALL_TIMEOUT_SEC` above `QUERY_TIMEOUT_SEC + 5` |
| Full workflow times out with retries | Raise `AGENT_GRAPH_TIMEOUT_SEC` (e.g. 180) |

---

## Windows notes

- Use full paths for `MCP_SERVER_DIR`: `C:\Users\...\custom-psql-mcp-server`
- PowerShell and bash examples in [getting-started.md](getting-started.md) both work with `uv run`

---

## Related

- MCP server configuration: [custom-psql-mcp-server/docs/configuration.md](../../custom-psql-mcp-server/docs/configuration.md)
- Security checklist: [security.md](security.md)
