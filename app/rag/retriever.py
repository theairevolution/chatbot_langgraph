from llama_index.core import VectorStoreIndex
from llama_index.core.retrievers import VectorIndexRetriever

from app.rag.ingestion import get_index
from app.config import settings


def build_retriever(index: VectorStoreIndex | None = None) -> VectorIndexRetriever:
    """Returns a LlamaIndex retriever with configured top-k."""
    if index is None:
        index = get_index()
    return index.as_retriever(similarity_top_k=settings.top_k)
