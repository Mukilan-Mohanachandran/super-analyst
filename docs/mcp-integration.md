# MCP Integration

How **super-analyst v0.1.0** uses [custom-psql-mcp-server](../../custom-psql-mcp-server/) (psql-mcp).

## Separation of concerns

| Component | Responsibility |
|-----------|----------------|
| **super-analyst** | Orchestration: intent, SQL generation, chat, retries |
| **psql-mcp** | Database execution: schema introspection, safe SQL |
| **PostgreSQL** | Data storage (optionally PostGIS) |

super-analyst is always an **MCP client**. It never connects to Postgres directly.

---

## MCP tools consumed

| Tool | Called from | Purpose |
|------|-------------|---------|
| `list_schemas` | schema_discovery | Enumerate schemas |
| `list_objects` | schema_discovery | List tables/views |
| `get_object_details` | schema_discovery | Column metadata |
| `get_table_relationships` | schema_discovery | FK graph for JOINs |
| `search_objects` | schema_discovery | Fuzzy table search |
| `sample_rows` | schema_discovery | Data preview |
| `execute_sql` | execute_mcp | Run read-only SELECT |

`explain_query` is available on the MCP server but not used by super-analyst v0.1.0.

---

## Recommended analytics sequence

For natural-language queries, the agent follows:

```
list_schemas → list_objects → get_object_details
→ [get_table_relationships] → generate_sql → execute_sql
```

See [psql-mcp RAG integration guide](../../custom-psql-mcp-server/docs/rag-integration.md) for the canonical pattern.

---

## Transport modes

### stdio (development)

super-analyst spawns the MCP server:

```
uv run --directory MCP_SERVER_DIR psql-mcp --access-mode=restricted
```

Environment forwarded via `Settings.mcp_subprocess_env()`:

- `DATABASE_URI`
- `ALLOWED_SCHEMAS`
- `ACCESS_MODE`
- `QUERY_TIMEOUT_SEC`

### streamable-http (production)

```mermaid
flowchart LR
    subgraph host [Host or Pod]
        Agent[super_analyst]
        MCP[psql_mcp port 8000]
    end
    DB[(PostgreSQL)]
    Agent -->|HTTP /mcp| MCP
    MCP --> DB
```

Start MCP:

```bash
cd custom-psql-mcp-server
TRANSPORT=streamable-http docker compose --profile full up
```

Configure agent:

```env
MCP_TRANSPORT=streamable-http
MCP_HTTP_URL=http://localhost:8000/mcp
```

---

## Session lifecycle

| Mode | MCP connection |
|------|----------------|
| One-shot query | Opened per query, closed after |
| Chat REPL | One session for entire REPL (`ChatSession`) |

Connection pooling on the MCP server side is reused across graph nodes within a session.

---

## Related documentation

| Document | Description |
|----------|-------------|
| [psql-mcp MCP tools](../../custom-psql-mcp-server/docs/mcp-tools.md) | Full tool API |
| [psql-mcp security](../../custom-psql-mcp-server/docs/security.md) | Database hardening |
| [psql-mcp RAG integration](../../custom-psql-mcp-server/docs/rag-integration.md) | Agentic RAG architecture |
