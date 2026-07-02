# Troubleshooting

Common issues when running **super-analyst v0.1.0** and how to resolve them.

For database connection errors, also see [psql-mcp troubleshooting](../../custom-psql-mcp-server/docs/troubleshooting.md).

---

## LLM / API errors

### `OpenAI API quota exceeded` / `insufficient_quota` (429)

**Cause:** No prepaid credits on your OpenAI account.

**Fix:**

1. Add credits at https://platform.openai.com/account/billing
2. Or switch to Anthropic:

```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
```

3. Use a cheaper model:

```env
OPENAI_MODEL=gpt-4o-mini
```

---

### `Configuration error: OPENAI_API_KEY is required`

**Cause:** Missing or empty API key in `.env`.

**Fix:** Set the key matching your `LLM_PROVIDER` in `.env`.

---

## Agent / graph errors

### `TaskGroup (1 sub-exception)` (cryptic message)

**Cause:** Underlying error wrapped in asyncio ExceptionGroup (common with MCP stdio).

**Fix:** Upgrade to latest super-analyst — errors are unwrapped with clear messages. The real error follows `Details:` in the output.

---

### `KeyError: 'plan'` or similar in planner

**Cause:** Unescaped JSON braces in planner prompt (fixed in v0.1.0).

**Fix:** Ensure you are on the latest code. Run `uv sync`.

---

### `Agent workflow timed out`

**Cause:** Total workflow exceeded `AGENT_GRAPH_TIMEOUT_SEC` (default 120s).

**Fix:**

```env
AGENT_GRAPH_TIMEOUT_SEC=180
```

Also simplify the question or reduce `MAX_SQL_RETRIES`.

---

## Intent routing issues

### "List all tables" goes to chat fast path (no data returned)

**Cause:** LLM classified schema listing as `meta` instead of `analytics`.

**Fix:**

- Upgrade to latest (intent heuristics override this)
- Rephrase: "show me all table names in the database"
- Check step panel: should show `intent=analytics`, not `intent=meta`

---

### Agent says "let me retrieve" but never queries database

**Cause:** Same as above — conversational/meta/off_scope fast path for a data request.

**Fix:** Same as table listing issue. Verify planner shows `intent=analytics`.

---

### Agent answers off-topic requests (poems, jokes, general knowledge)

**Cause:** Request was classified as `conversational` instead of `off_scope`, or an older build without refusal prompts.

**Fix:**

- Upgrade to latest — `off_scope` intent and heuristics refuse creative/general requests
- Check step panel: should show `intent=off_scope`, not `intent=conversational`
- Rephrase as a data question if you meant to query the database

**Expected refusal example:** "tell me a poem" → polite decline and suggestion to ask about PostgreSQL/PostGIS data.

---

## Query / timeout errors

### `Query execution timed out after 30 seconds`

**Cause:** SQL scan too heavy for `QUERY_TIMEOUT_SEC`.

**Fix:**

- Agent auto-retries with simplified SQL (up to `MAX_SQL_RETRIES`)
- Narrow the question (date range, filters)
- Raise timeout only after optimizing SQL:

```env
QUERY_TIMEOUT_SEC=60
MCP_CALL_TIMEOUT_SEC=65
```

---

### `column "foo" does not exist`

**Cause:** LLM hallucinated a column name.

**Fix:** Agent auto-retries with schema context. If persistent, ask about a specific table first to populate schema cache.

---

## MCP connection errors

### MCP server fails to start (stdio)

**Cause:** Wrong `MCP_SERVER_DIR` or missing `uv` in psql-mcp project.

**Fix:**

```bash
# Verify path exists
ls MCP_SERVER_DIR

# Test MCP server directly
cd custom-psql-mcp-server
uv run psql-mcp --access-mode=restricted
```

---

### `Could not connect to the MCP server` (HTTP)

**Cause:** MCP server not running on `MCP_HTTP_URL`.

**Fix:**

```bash
cd custom-psql-mcp-server
TRANSPORT=streamable-http docker compose --profile full up
curl http://localhost:8000/mcp
```

---

## Database errors

For SSL, connection timeout, and credential issues, see [psql-mcp troubleshooting](../../custom-psql-mcp-server/docs/troubleshooting.md).

---

## Diagnostic commands

```bash
# Verify local setup
uv run python scripts/verify_setup.py

# Run unit tests
uv run pytest tests -v

# Verbose one-shot (see step panel)
uv run super-analyst -v "your question"

# Test MCP server independently
cd ../custom-psql-mcp-server
uv run python scripts/test_connection.py
```

---

## Getting help

1. Check step panel (`-v` or `/steps` in chat) for which node failed
2. Review [agent-workflow.md](agent-workflow.md) for expected behavior
3. Open an issue with: query text, step panel output, and `.env` layout (no secrets)
