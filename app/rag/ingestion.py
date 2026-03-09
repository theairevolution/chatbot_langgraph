from pathlib import Path

from llama_index.core import (
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
    Settings as LlamaSettings,
)
from llama_index.core.node_parser import SentenceSplitter

from app.rag.embeddings import get_embed_model
from app.rag.vector_store import get_vector_store
from app.config import settings as app_settings


def _configure_llama_settings():
    LlamaSettings.embed_model = get_embed_model()
    LlamaSettings.chunk_size = app_settings.chunk_size
    LlamaSettings.chunk_overlap = app_settings.chunk_overlap
    # Disable the default LLM (we use LangChain's Bedrock instead)
    LlamaSettings.llm = None


def ingest_documents(source_path: str | Path) -> VectorStoreIndex:
    """
    Load documents from source_path, chunk, embed with Titan V2,
    and store in pgvector. Returns a VectorStoreIndex.
    """
    _configure_llama_settings()

    reader = SimpleDirectoryReader(
        input_dir=str(source_path),
        recursive=True,
    )
    documents = reader.load_data()

    parser = SentenceSplitter(
        chunk_size=app_settings.chunk_size,
        chunk_overlap=app_settings.chunk_overlap,
    )
    nodes = parser.get_nodes_from_documents(documents)

    vector_store = get_vector_store()
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    index = VectorStoreIndex(
        nodes,
        storage_context=storage_context,
        show_progress=True,
    )
    return index


def get_index() -> VectorStoreIndex:
    """Reconnect to an existing pgvector index without re-ingesting."""
    _configure_llama_settings()
    vector_store = get_vector_store()
    return VectorStoreIndex.from_vector_store(vector_store=vector_store)
