# Super Analyst

LangGraph agentic RAG over MCP for structured data analysis. Ask natural-language questions about your Postgres/PostGIS data — super-analyst discovers schema, generates SQL, executes via [psql-mcp](https://github.com/), and returns human-readable answers with self-correction on errors and timeouts.

**Release v0.1.0** — [Release Notes](RELEASE_NOTES_v0.1.0.md) | [Changelog](CHANGELOG.md) | **[Full Documentation](docs/README.md)**

## Prerequisites

| Component | Version |
|-----------|---------|
| Python | 3.12+ |
| uv | Latest |
| psql-mcp | [custom-psql-mcp-server](../custom-psql-mcp-server/) |
| PostgreSQL | 12+ (PostGIS optional) |
| LLM API key | OpenAI or Anthropic |

## Quick start

```bash
cd super-analyst
uv sync
cp .env.example .env
# Edit DATABASE_URI, OPENAI_API_KEY, MCP_SERVER_DIR
uv run python scripts/verify_setup.py
uv run super-analyst chat
```

## CLI at a glance

| Command | Description |
|---------|-------------|
| `uv run super-analyst` | Interactive chat REPL |
| `uv run super-analyst "query"` | One-shot question |
| `uv run super-analyst -v "query"` | One-shot with step panel |

## Documentation

| Guide | Description |
|-------|-------------|
| [Getting Started](docs/getting-started.md) | Install through first query |
| [Architecture](docs/architecture.md) | System design and graph |
| [Configuration](docs/configuration.md) | All environment variables |
| [Observability](docs/observability.md) | Langfuse tracing (optional) |
| [Troubleshooting](docs/troubleshooting.md) | Common errors and fixes |
| [Documentation index](docs/README.md) | Full reading order |

## Tests

```bash
uv run pytest tests -v
```

60 unit tests cover routing, memory, intent, observability, and MCP helpers.

## License

[MIT](LICENSE)
