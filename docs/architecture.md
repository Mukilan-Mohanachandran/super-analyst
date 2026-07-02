# Architecture

System design for **super-analyst v0.1.0**.

## Three-layer model

super-analyst is the **orchestration layer**. [psql-mcp](../../custom-psql-mcp-server/) is the **database execution layer**. The LLM is the **reasoning layer**.

```mermaid
flowchart TB
    User[User CLI] --> Agent[super_analyst LangGraph]
    Agent --> MCP[psql_mcp MCP Server]
    MCP --> DB[PostgreSQL PostGIS]
```

super-analyst does **not** handle vector search, embeddings, or document chunking. Those belong in a future RAG ingestion pipeline.

---

## LangGraph workflow

```mermaid
flowchart TD
    Start[START] --> planner
    planner -->|conversational_meta_or_off_scope| chat_response
    planner -->|analytics_needs_schema| schema_discovery
    planner -->|analytics_cached_schema| generate_sql
    schema_discovery --> generate_sql
    generate_sql --> execute_mcp
    execute_mcp -->|error_and_retries_left| generate_sql
    execute_mcp -->|success_or_max_retries| format_response
    chat_response --> EndNode[END]
    format_response --> EndNode
```

---

## Graph nodes

| Node | Responsibility |
|------|----------------|
| `planner` | Classify intent; decide if schema discovery is needed |
| `schema_discovery` | MCP introspection (`list_objects`, `get_object_details`, etc.) |
| `generate_sql` | LLM writes read-only PostGIS-aware SELECT |
| `execute_mcp` | Run SQL via `execute_sql` MCP tool |
| `format_response` | Convert query results to natural language |
| `chat_response` | Direct LLM reply for conversational/meta/off_scope (no database) |

See [agent-workflow.md](agent-workflow.md) for routing and retry details.

---

## Intent routing

| Intent | Examples | Path | MCP/SQL |
|--------|----------|------|---------|
| `analytics` | counts, filters, list tables, spatial queries | Full pipeline | Yes |
| `conversational` | greetings, thanks, brief pleasantries | planner → chat_response | No |
| `meta` | "what tools do you have", "how do you work" | planner → chat_response | No |
| `off_scope` | poems, jokes, general knowledge, unrelated tasks | planner → chat_response (refusal) | No |

Schema and table listing requests are **analytics**, not meta. Intent heuristics provide a regex safety net when the LLM misclassifies. Creative or general requests are routed to `off_scope` even if the LLM labels them conversational.

---

## AgentState

State travels through every node (`src/super_analyst/state.py`):

| Field | Type | Purpose |
|-------|------|---------|
| `user_query` | str | Current user message |
| `chat_history` | str | Formatted prior turns for prompts |
| `intent` | str | `analytics`, `conversational`, `meta`, or `off_scope` |
| `plan` | str | Planner output |
| `needs_schema` | bool | Whether to run schema_discovery |
| `schema_context` | str | MCP introspection results |
| `sql_draft` | str | Generated SQL |
| `db_error` | str \| None | Last execution error |
| `error_type` | str \| None | `column_error`, `timeout`, or `other` |
| `raw_result` | dict \| None | MCP query result envelope |
| `final_response` | str | Answer shown to user |
| `retry_count` | int | Self-correction attempt counter |
| `messages` | list | LangChain message history |

---

## Session memory

`ChatSession` (`src/super_analyst/chat/session.py`) holds:

- **Conversation history** — last N turns (`CHAT_HISTORY_MAX_TURNS`)
- **Schema cache** — `schema_context` reused on follow-up analytics queries
- **Long-lived MCP connection** — one subprocess/HTTP session for the entire REPL

Memory is **in-session only** — cleared when the REPL exits.

---

## Project structure

```
super-analyst/
├── src/super_analyst/
│   ├── cli.py                 # CLI entrypoint
│   ├── runner.py              # Chat REPL + run_agent
│   ├── graph.py               # LangGraph definition
│   ├── state.py               # AgentState
│   ├── config.py              # Settings
│   ├── errors.py              # Exception formatting
│   ├── chat/                  # Session, memory, Rich display
│   ├── mcp/                   # MCP client + tool wrappers
│   ├── llm/                   # OpenAI / Anthropic factory
│   ├── nodes/                 # Graph nodes + intent heuristics
│   └── prompts/               # LLM system prompts
├── tests/
├── docs/
└── scripts/
```
