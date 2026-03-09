from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

from app.rag.retriever import build_retriever

# Lazy-initialized to avoid heavy startup cost
_retriever = None


def _get_retriever():
    global _retriever
    if _retriever is None:
        _retriever = build_retriever()
    return _retriever


@tool
def search_knowledge_base(query: str) -> str:
    """
    Search the internal knowledge base for information about the query.
    Use this tool when the user asks about topics that may be in uploaded
    documents or the internal document store.
    Returns the most relevant document excerpts.
    """
    retriever = _get_retriever()
    nodes = retriever.retrieve(query)
    if not nodes:
        return "No relevant documents found in the knowledge base."
    results = []
    for i, node in enumerate(nodes, 1):
        source = node.metadata.get("file_name", "unknown")
        results.append(f"[{i}] Source: {source}\n{node.text}")
    return "\n\n---\n\n".join(results)


_ddg_search = DuckDuckGoSearchRun()


@tool
def search_web(query: str) -> str:
    """
    Search the web using DuckDuckGo for current or publicly available information.
    Use this tool when the user asks about recent events, facts not likely in the
    knowledge base, or when the knowledge base search returns insufficient results.
    """
    return _ddg_search.run(query)


TOOLS = [search_knowledge_base, search_web]
