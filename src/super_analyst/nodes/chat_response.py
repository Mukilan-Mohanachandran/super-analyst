"""Direct chat response node — bypasses SQL/MCP for non-analytics intents."""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from super_analyst.prompts.chat import CHAT_USER, CONVERSATIONAL_SYSTEM, META_SYSTEM, OFF_SCOPE_SYSTEM
from super_analyst.state import AgentState


def create_chat_response_node(llm: BaseChatModel):
    async def chat_response(state: AgentState) -> dict:
        intent = state.get("intent", "conversational")
        if intent == "meta":
            system = META_SYSTEM
        elif intent == "off_scope":
            system = OFF_SCOPE_SYSTEM
        else:
            system = CONVERSATIONAL_SYSTEM
        messages = [
            SystemMessage(content=system),
            HumanMessage(
                content=CHAT_USER.format(
                    chat_history=state.get("chat_history") or "(no prior conversation)",
                    user_query=state["user_query"],
                )
            ),
        ]
        response = await llm.ainvoke(messages)
        text = str(response.content)
        return {
            "final_response": text,
            "messages": [
                HumanMessage(content=state["user_query"]),
                AIMessage(content=text),
            ],
        }

    return chat_response
