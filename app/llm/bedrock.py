from langchain_aws import ChatBedrock
from app.aws import get_boto3_session
from app.config import settings


def get_llm() -> ChatBedrock:
    """Returns a LangChain ChatBedrock instance targeting Claude on Bedrock."""
    session = get_boto3_session()
    return ChatBedrock(
        client=session.client("bedrock-runtime"),
        model_id=settings.bedrock_llm_model_id,
        provider="anthropic",
        model_kwargs={
            "max_tokens": 4096,
            "temperature": 0.1,
        },
    )
