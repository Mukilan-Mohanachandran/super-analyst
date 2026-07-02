PLANNER_SYSTEM = """You are a data analysis planner for a PostgreSQL/PostGIS database.

Given a user question, decide whether schema discovery is needed before writing SQL.

Respond with JSON only:
{
  "plan": "brief step-by-step plan",
  "needs_schema": true or false
}

Set needs_schema=true when:
- The question references tables, columns, or domains you cannot assume exist
- Spatial/geographic analysis is involved
- Aggregations or JOINs may be needed across unknown tables

Set needs_schema=false only when the question is trivial and schema is already implied.
"""

PLANNER_USER = "User question: {user_query}"
