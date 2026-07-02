# super-analyst v0.1.0 Release Notes

**Release date:** July 2, 2026  
**Version:** 0.1.0  
**Companion dependency:** [custom-psql-mcp-server](../custom-psql-mcp-server/) v0.1.0+

---

## Overview

**super-analyst** is a LangGraph-powered CLI agent that acts as an MCP client to your Postgres/PostGIS database. It turns natural-language questions into schema-grounded SQL, executes queries through psql-mcp, and returns human-readable answers.

This is the inaugural release.

---

## Highlights

- **LangGraph orchestration** — planner, schema discovery, SQL generation, MCP execution, response formatting
- **MCP client** — stdio (dev) and streamable-http (production)
- **Self-correction** — retries on SQL errors and timeouts (up to 3 attempts)
- **Interactive chat REPL** — in-session memory, schema cache, Rich step panels
- **Intent routing** — analytics, conversational, meta, and off_scope with fast-path bypass
- **Intent heuristics** — safety net for schema/table listing and off-topic requests
- **Langfuse observability** — optional OpenTelemetry + OpenInference tracing (disabled by default)
- **Dual LLM** — OpenAI and Anthropic via configuration
- **Timeout protection** — five-layer defense against runaway queries
- **60 unit tests**

---

## Architecture

```
User → super-analyst (LangGraph) → psql-mcp (MCP) → PostgreSQL
```

Intent routing sends conversational, meta, and off_scope messages to a fast path (no SQL/MCP). Analytics questions use the full pipeline.

See [docs/architecture.md](docs/architecture.md) for the full graph diagram.

---

## Requirements

| Component | Version |
|-----------|---------|
| Python | 3.12+ |
| uv | Latest |
| psql-mcp | custom-psql-mcp-server |
| LLM API | OpenAI or Anthropic |

---

## Quick install

```bash
cd super-analyst
uv sync
cp .env.example .env
uv run python scripts/verify_setup.py
uv run super-analyst chat
```

Full walkthrough: [docs/getting-started.md](docs/getting-started.md)

---

## Known limitations

- In-session memory only (no disk persistence)
- No vector RAG / document embeddings (Phase 2)
- Single data source (Postgres via MCP)
- CLI only (no web API)
- OpenAI API requires prepaid credits

---

## Breaking changes

None — initial release.

---

## Upgrade path

Not applicable for v0.1.0. See [CHANGELOG.md](CHANGELOG.md) for future versions.

---

## Documentation

| Document | Description |
|----------|-------------|
| [docs/README.md](docs/README.md) | Documentation hub and reading order |
| [docs/getting-started.md](docs/getting-started.md) | Install and first query |
| [docs/architecture.md](docs/architecture.md) | System design |
| [docs/configuration.md](docs/configuration.md) | Environment variables |
| [docs/agent-workflow.md](docs/agent-workflow.md) | Nodes, routing, retries |
| [docs/chat-interface.md](docs/chat-interface.md) | REPL and step panels |
| [docs/mcp-integration.md](docs/mcp-integration.md) | psql-mcp integration |
| [docs/operations.md](docs/operations.md) | Dev and production deployment |
| [docs/security.md](docs/security.md) | Production checklist |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Common errors |
| [docs/observability.md](docs/observability.md) | Langfuse tracing (optional) |

---

## Feedback

Open an issue or pull request in the project repository.
