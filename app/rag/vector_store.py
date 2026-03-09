from llama_index.vector_stores.postgres import PGVectorStore
from app.config import settings


def get_vector_store() -> PGVectorStore:
    """Returns a PGVectorStore connected to the PostgreSQL container."""
    return PGVectorStore.from_params(
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
        table_name=settings.postgres_vector_table,
        embed_dim=settings.embedding_dim,
        perform_setup=True,
    )
