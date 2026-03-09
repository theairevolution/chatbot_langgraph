from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # AWS
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_session_token: str | None = None
    aws_default_region: str = "us-east-1"

    # Bedrock
    bedrock_llm_model_id: str = "anthropic.claude-3-5-sonnet-20241022-v2:0"
    bedrock_embedding_model_id: str = "amazon.titan-embed-text-v2:0"

    # PostgreSQL
    postgres_user: str = "chatbot"
    postgres_password: str
    postgres_db: str = "chatbot_db"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_vector_table: str = "document_embeddings"

    # RAG
    embedding_dim: int = 1024
    chunk_size: int = 512
    chunk_overlap: int = 64
    top_k: int = 5

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()
