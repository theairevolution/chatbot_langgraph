from langchain_core.messages import SystemMessage

from app.llm.bedrock import get_llm
from app.agent.tools import TOOLS
from app.agent.state import AgentState

SYSTEM_PROMPT = """You are a knowledgeable assistant with access to two tools:
1. `search_knowledge_base` — searches internal documents uploaded by the user.
2. `search_web` — performs a live DuckDuckGo web search.

Decision rules:
- Prefer `search_knowledge_base` for questions about uploaded or internal documents.
- Use `search_web` for current events, news, or topics unlikely to be in the documents.
- You may call both tools if a comprehensive answer requires it.
- Always cite your sources clearly.
- If no tool provides useful results, say so honestly.
"""

_llm_with_tools = None


def _get_llm():
    global _llm_with_tools
    if _llm_with_tools is None:
        _llm_with_tools = get_llm().bind_tools(TOOLS)
    return _llm_with_tools


def agent_node(state: AgentState) -> AgentState:
    """
    Main agent node: calls the LLM with all messages and bound tools.
    The LLM decides whether to respond directly or invoke a tool.
    """
    llm = _get_llm()
    messages = list(state["messages"])

    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm.invoke(messages)
    return {"messages": [response]}
