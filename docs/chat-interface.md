# Chat Interface

Interactive REPL, memory, and step visibility for **super-analyst v0.1.0**.

## CLI modes

| Command | Mode | Step panel |
|---------|------|------------|
| `super-analyst` | Chat REPL (default) | On (`CHAT_VERBOSE=true`) |
| `super-analyst chat` | Chat REPL | On |
| `super-analyst chat --quiet` | Chat REPL | Off |
| `super-analyst "query"` | One-shot | Off |
| `super-analyst -v "query"` | One-shot | On |

---

## REPL commands

| Command | Action |
|---------|--------|
| `/exit`, `/quit` | End session |
| `/clear` | Reset conversation memory and schema cache |
| `/history` | Show conversation so far |
| `/steps` | Toggle Rich step progress panel |

---

## Rich step panel

Progress renders on **stderr** via a live Rich panel. Final answers render on **stdout** in a green Assistant panel.

### What each node displays

| Node | Panel content |
|------|---------------|
| `planner` | Intent, plan, schema decision |
| `schema_discovery` | Number of tables inspected |
| `generate_sql` | SQL preview (truncated) |
| `execute_mcp` | Row count + timing, or error with attempt number |
| `format_response` | Answer preview |
| `chat_response` | Reply preview (fast path) |

### Fast path (2 steps)

For conversational, meta, and off-scope messages:

| Intent | Example | Result |
|--------|---------|--------|
| `conversational` | "hey", "thanks" | Brief friendly reply |
| `meta` | "what tools do you have?" | Capabilities explanation |
| `off_scope` | "tell me a poem" | Polite refusal + redirect to data questions |

```
planner → chat_response
```

No SQL generation or MCP execution.

### Full analytics path (5+ steps)

```
planner → schema_discovery → generate_sql → execute_mcp → format_response
```

Retries add extra `generate_sql` → `execute_mcp` cycles.

---

## Memory semantics

| Property | Behavior |
|----------|----------|
| Scope | In-session only (cleared on exit) |
| Cap | `CHAT_HISTORY_MAX_TURNS` (default 10 user+assistant pairs) |
| Injection | Prior turns passed to planner, SQL generator, and response formatter |
| Schema cache | `schema_context` stored after first discovery; reused on follow-ups |

`/clear` resets both history and schema cache.

---

## Follow-up queries

After an analytics question, follow-ups like "break that down by zone" reuse cached schema and skip `schema_discovery` when the planner sets `needs_schema=false`.

---

## Output conventions

| Stream | Content |
|--------|---------|
| stdout | Final assistant answers (scripting-friendly) |
| stderr | Step panels, errors, status messages |

Pipe stdout for automation:

```bash
uv run super-analyst "count violations today" 2>/dev/null
```
