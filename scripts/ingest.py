#!/usr/bin/env python3
"""
Batch document ingestion script.

Usage (from project root):
  # Inside Docker:
  docker compose exec app python scripts/ingest.py

  # Locally (with .env present):
  python scripts/ingest.py

  # Custom path:
  python scripts/ingest.py --path /path/to/docs
"""
import sys
import argparse
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.rag.ingestion import ingest_documents
from app.config import settings


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into pgvector")
    parser.add_argument(
        "--path",
        default="./docs",
        help="Directory containing documents to ingest (default: ./docs)",
    )
    args = parser.parse_args()

    source_path = Path(args.path).resolve()
    if not source_path.exists():
        print(f"ERROR: Path does not exist: {source_path}")
        sys.exit(1)

    files = [f for f in source_path.glob("**/*") if f.is_file() and not f.name.startswith(".")]
    if not files:
        print(f"No files found in {source_path}")
        sys.exit(0)

    print(f"Found {len(files)} file(s) in {source_path}")
    print(f"Connecting to PostgreSQL at {settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}")
    print(f"Vector table: data_{settings.postgres_vector_table}")
    print(f"Embedding model: {settings.bedrock_embedding_model_id}")
    print()

    ingest_documents(source_path)
    print(f"\nSuccessfully ingested {len(files)} document(s).")


if __name__ == "__main__":
    main()
