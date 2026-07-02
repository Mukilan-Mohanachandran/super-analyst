"""SQL generation node with retry-aware prompts."""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from super_analyst.mcp.tools import extract_sql
from super_analyst.prompts.sql_generator import (
    RETRY_SECTION_COLUMN,
    RETRY_SECTION_OTHER,
    RETRY_SECTION_TIMEOUT,
    SQL_GENERATOR_SYSTEM,
    SQL_GENERATOR_USER,
)
from super_analyst.state import AgentState


def _retry_section(state: AgentState) -> str:
    if not state.get("db_error"):
        return ""
    error_type = state.get("error_type") or "other"
    template = RETRY_SECTION_OTHER
    if error_type == "timeout":
        template = RETRY_SECTION_TIMEOUT
    elif error_type == "column_error":
        template = RETRY_SECTION_COLUMN
    return template.format(
        error_type=error_type,
        db_error=state["db_error"],
        sql_draft=state.get("sql_draft", ""),
    )


def create_generate_sql_node(llm: BaseChatModel):
    async def generate_sql(state: AgentState) -> dict:
        retry_section = _retry_section(state)
        messages = [
            SystemMessage(content=SQL_GENERATOR_SYSTEM),
            HumanMessage(
                content=SQL_GENERATOR_USER.format(
                    chat_history=state.get("chat_history") or "(no prior conversation)",
                    user_query=state["user_query"],
                    schema_context=state.get("schema_context") or "(no schema context)",
                    retry_section=retry_section,
                )
            ),
        ]
        response = await llm.ainvoke(messages)
        sql_draft = extract_sql(str(response.content))
        return {"sql_draft": sql_draft, "db_error": None, "error_type": None}

    return generate_sql
