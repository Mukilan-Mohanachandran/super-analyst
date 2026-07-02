"""Schema discovery node — introspects database via MCP tools."""

from __future__ import annotations

import json
import re

from super_analyst.mcp.tools import McpTools
from super_analyst.state import AgentState

STOPWORDS = {
    "a", "an", "the", "in", "on", "at", "for", "to", "of", "and", "or", "is", "are",
    "was", "were", "how", "many", "much", "what", "which", "where", "when", "last",
    "this", "that", "from", "with", "by", "all", "show", "me", "get", "find", "count",
    "month", "year", "week", "day", "today", "yesterday", "downtown", "near", "within",
}


def _search_terms(query: str) -> list[str]:
    words = re.findall(r"[a-zA-Z_]{3,}", query.lower())
    terms = [w for w in words if w not in STOPWORDS]
    if not terms:
        terms = ["violation", "traffic"]
    return terms[:5]


def create_schema_discovery_node(mcp: McpTools):
    async def schema_discovery(state: AgentState) -> dict:
        parts: list[str] = []
        schemas = await mcp.list_schemas()
        parts.append(f"schemas: {json.dumps(schemas, default=str)[:2000]}")

        schema_name = "public"
        if isinstance(schemas, list) and schemas:
            first = schemas[0]
            if isinstance(first, dict) and first.get("schema_name"):
                schema_name = first["schema_name"]

        tables = await mcp.list_objects(schema_name, "table")
        parts.append(f"tables_in_{schema_name}: {json.dumps(tables, default=str)[:3000]}")

        seen: set[tuple[str, str]] = set()
        for term in _search_terms(state["user_query"]):
            matches = await mcp.search_objects(term)
            if not isinstance(matches, list):
                continue
            for match in matches[:3]:
                if not isinstance(match, dict):
                    continue
                key = (match.get("schema", schema_name), match.get("name", ""))
                if not key[1] or key in seen:
                    continue
                seen.add(key)
                details = await mcp.get_object_details(key[0], key[1])
                parts.append(
                    f"details_{key[0]}.{key[1]}: {json.dumps(details, default=str)[:2500]}"
                )

        if len(seen) > 1:
            relationships = await mcp.get_table_relationships(schema_name)
            parts.append(f"relationships: {json.dumps(relationships, default=str)[:2000]}")

        for schema, name in list(seen)[:2]:
            sample = await mcp.sample_rows(schema, name, limit=3)
            parts.append(f"sample_{schema}.{name}: {json.dumps(sample, default=str)[:1500]}")

        return {"schema_context": "\n\n".join(parts)}

    return schema_discovery
