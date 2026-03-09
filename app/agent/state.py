from typing import Annotated, Sequence
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State passed between all LangGraph nodes."""
    messages: Annotated[Sequence[BaseMessage], add_messages]
