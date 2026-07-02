# Security

Security model and production checklist for **super-analyst v0.1.0**.

## Defense-in-depth chain

```mermaid
flowchart LR
    AgentPrompts[Agent prompts SELECT only] --> MCPRestricted[MCP restricted mode]
    MCPRestricted --> ASTValidation[pglast AST validation]
    ASTValidation --> DBRole[mcp_readonly DB role]
    DBRole --> Timeouts[Query timeouts]
```

super-analyst never bypasses psql-mcp security. All database access goes through MCP tools.

---

## Secrets management

| Secret | Storage | Never |
|--------|---------|-------|
| `OPENAI_API_KEY` | `.env` (local) | Commit to git |
| `ANTHROPIC_API_KEY` | `.env` (local) | Commit to git |
| `DATABASE_URI` | `.env` (local) | Commit to git |

`.env` is in `.gitignore`. Use `.env.example` with placeholder values for documentation.

Rotate API keys if `.env` was ever shared or committed.

---

## Read-only data access

| Layer | Control |
|-------|---------|
| Agent SQL prompts | Instruct LLM to generate SELECT only |
| psql-mcp | `ACCESS_MODE=restricted` — blocks destructive SQL |
| pglast | AST validation before execution |
| Database role | `mcp_readonly` with limited grants |
| Schema allowlist | `ALLOWED_SCHEMAS=public` |

Set up the database role using [psql-mcp security guide](../../custom-psql-mcp-server/docs/security.md).

---

## Query timeout as protection

Timeouts limit runaway queries and reduce data exfiltration volume:

- `QUERY_TIMEOUT_SEC` — server-side kill
- `MCP_CALL_TIMEOUT_SEC` — client-side hang detection
- `AGENT_GRAPH_TIMEOUT_SEC` — workflow cap
- `MAX_SQL_RETRIES` — limits retry amplification

---

## LLM prompt injection

Agents can be tricked into generating harmful SQL. Mitigations:

1. psql-mcp restricted mode blocks destructive statements even if the LLM is tricked
2. `ALLOWED_SCHEMAS` limits visible data
3. `mcp_readonly` DB role is a second line of defense
4. `MAX_ROWS` on MCP server caps rows per query

---

## Production checklist

- [ ] `ACCESS_MODE=restricted` on psql-mcp
- [ ] `ALLOWED_SCHEMAS` set to minimum required schemas
- [ ] Dedicated `mcp_readonly` database role (not superuser)
- [ ] `DATABASE_URI` uses read-only credentials
- [ ] API keys in `.env` only, not in shell history or CI logs
- [ ] `QUERY_TIMEOUT_SEC` set appropriately (30s default)
- [ ] Run [psql-mcp adversarial tests](../../custom-psql-mcp-server/docs/security.md) before production
- [ ] Use `streamable-http` with network isolation in production
- [ ] Prefer `gpt-4o-mini` or cost-controlled model for high-volume use

---

## Related

- [psql-mcp security.md](../../custom-psql-mcp-server/docs/security.md) — database hardening
- [configuration.md](configuration.md) — security-related env vars
