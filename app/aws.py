import boto3
from app.config import settings


def get_boto3_session() -> boto3.Session:
    """Returns a boto3 Session using credentials from settings."""
    return boto3.Session(
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
        aws_session_token=settings.aws_session_token,
        region_name=settings.aws_default_region,
    )
