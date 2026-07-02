# super-analyst Documentation

Welcome to the **super-analyst v0.1.0** documentation. This guide covers installation, architecture, configuration, the agent workflow, chat interface, MCP integration, operations, security, observability, and troubleshooting.

**Current release:** v0.1.0

---

## Recommended reading order

1. **[Getting Started](getting-started.md)** — Install, configure, and run your first query
2. **[Architecture](architecture.md)** — System design, graph, state, intents
3. **[Configuration](configuration.md)** — Environment variables, LLM and MCP transports
4. **[Agent Workflow](agent-workflow.md)** — Nodes, routing, retries, timeouts
5. **[Chat Interface](chat-interface.md)** — REPL, memory, Rich step panels
6. **[MCP Integration](mcp-integration.md)** — How the agent uses psql-mcp
7. **[Operations](operations.md)** — Dev vs production deployment
8. **[Security](security.md)** — Secrets, read-only chain, production checklist
9. **[Troubleshooting](troubleshooting.md)** — Common errors and fixes
10. **[Observability](observability.md)** — Langfuse tracing, metrics, and quality evaluators

---

## Release information

| Resource | Link |
|----------|------|
| Release notes | [RELEASE_NOTES_v0.1.0.md](../RELEASE_NOTES_v0.1.0.md) |
| Changelog | [CHANGELOG.md](../CHANGELOG.md) |
| Source README | [README.md](../README.md) |

---

## Quick links

| Action | Command |
|--------|---------|
| Verify setup | `uv run python scripts/verify_setup.py` |
| Run tests | `uv run pytest tests -v` |
| Start chat | `uv run super-analyst chat` |
| Verbose query | `uv run super-analyst -v "your question"` |
| Lint | `uv run ruff check src tests` |

---

## Related projects

| Project | Role |
|---------|------|
| [custom-psql-mcp-server](../../custom-psql-mcp-server/) | Postgres MCP server (database layer) |
| [psql-mcp getting-started](../../custom-psql-mcp-server/docs/getting-started.md) | Database and MCP server setup |
| [psql-mcp MCP tools](../../custom-psql-mcp-server/docs/mcp-tools.md) | Tool API reference |
| [psql-mcp RAG integration](../../custom-psql-mcp-server/docs/rag-integration.md) | Agentic RAG architecture |

---

## Feature matrix (v0.1.0)

| Feature | Status |
|---------|--------|
| Natural-language to SQL analytics | Shipped |
| Schema discovery via MCP | Shipped |
| Self-correction on SQL errors | Shipped |
| Query timeout protection | Shipped |
| Interactive chat REPL | Shipped |
| In-session memory | Shipped |
| Rich step visibility | Shipped |
| Intent routing (analytics / chat / meta / off_scope) | Shipped |
| Intent heuristics safety net | Shipped |
| OpenAI + Anthropic LLM | Shipped |
| stdio + HTTP MCP transport | Shipped |
| Langfuse observability (OTel + OpenInference) | Shipped |
| Vector RAG / embeddings | Planned |
| Web API | Planned |
| Persistent chat history | Planned |

---

## Architecture at a glance

```
User → super-analyst (LangGraph) → psql-mcp (MCP) → PostgreSQL
```

super-analyst is the **orchestration layer**. It does not handle vector search or document embeddings.
