from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.state import AgentState
from app.agent.nodes import agent_node
from app.agent.tools import TOOLS


def build_graph():
    """
    Constructs and compiles the LangGraph agent.

    Flow:
        START → agent → tools_condition → tools → agent (loop back)
                                        ↘ END
    """
    graph = StateGraph(AgentState)

    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(TOOLS))

    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")

    return graph.compile()


# Compiled once at import time
compiled_graph = build_graph()
