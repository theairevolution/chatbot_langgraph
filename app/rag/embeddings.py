from llama_index.embeddings.bedrock import BedrockEmbedding
from app.aws import get_boto3_session
from app.config import settings


def get_embed_model() -> BedrockEmbedding:
    """Returns a LlamaIndex BedrockEmbedding using Amazon Titan Embeddings V2."""
    session = get_boto3_session()
    return BedrockEmbedding(
        model_name=settings.bedrock_embedding_model_id,
        client=session.client("bedrock-runtime"),
    )
