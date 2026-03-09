# RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot powered by AWS Bedrock (Anthropic Claude), LlamaIndex, LangGraph, and Chainlit. Runs entirely locally using Docker Compose.

## Architecture

```
User (Chainlit UI)
       │
       ▼
 LangGraph Agent (LangChain)
    ├── search_knowledge_base ──► LlamaIndex retriever ──► PostgreSQL + pgvector
    └── search_web            ──► DuckDuckGo
       │
       ▼
 AWS Bedrock (Anthropic Claude)
```

| Component | Technology |
|---|---|
| LLM | AWS Bedrock — Anthropic Claude 3.5 Sonnet |
| Embeddings | AWS Bedrock — Amazon Titan Embeddings V2 |
| Document processing | LlamaIndex |
| Agent orchestration | LangGraph |
| Vector database | PostgreSQL + pgvector |
| Web search | DuckDuckGo (no API key) |
| UI | Chainlit |
| Infrastructure | Docker + Docker Compose |

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/)
- AWS account with **Bedrock access enabled** in your region
- AWS IAM credentials with permission to invoke Bedrock models:
  - `anthropic.claude-3-5-sonnet-20241022-v2:0`
  - `amazon.titan-embed-text-v2:0`

> **Note:** You must [request access](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html) to Anthropic and Titan models in the AWS Bedrock console before use.

---

## Quick Start

### 1. Clone and configure

```bash
git clone <repo-url>
cd chatbot
cp .env.example .env
```

Edit `.env` and fill in your values:

```ini
# Required: your AWS credentials
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_DEFAULT_REGION=us-east-1

# Required: choose a database password
POSTGRES_PASSWORD=your_secure_password

# The rest can stay as defaults
```

> When running inside Docker Compose, `POSTGRES_HOST` is automatically overridden to `postgres` (the service name). You do not need to change it in `.env`.

### 2. Start all services

```bash
docker compose up --build
```

This starts:
- **PostgreSQL + pgvector** on port `5432` (with the `vector` extension enabled automatically)
- **Chainlit app** on port `8000`

### 3. Open the UI

Visit [http://localhost:8000](http://localhost:8000)

---

## Adding Documents to the Knowledge Base

### Option A — Upload via the UI

When you start a new chat session, the app prompts you to upload files. Supported formats: **PDF, DOCX, TXT**. Files are ingested into pgvector immediately.

You can also attach files mid-conversation using the paperclip icon.

### Option B — Batch ingest from the `docs/` folder

1. Copy your documents into the `docs/` directory
2. Run the ingestion script:

```bash
# Inside Docker Compose (recommended):
docker compose exec app python scripts/ingest.py

# Custom path:
docker compose exec app python scripts/ingest.py --path /app/docs/subfolder
```

The script recursively processes all files in the target directory, chunks them, embeds them with Titan V2, and stores the vectors in pgvector.

---

## Running Locally (without Docker)

If you prefer to run the app directly:

```bash
# 1. Start only the database
docker compose up postgres -d

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set POSTGRES_HOST to localhost in .env
#    (it defaults to "localhost" already, only Docker overrides it)

# 5. Run the app
chainlit run app/main.py
```

---

## Project Structure

```
chatbot/
├── .env.example              # Configuration template
├── docker-compose.yml        # Service definitions
├── Dockerfile                # App container
├── requirements.txt          # Python dependencies
├── chainlit.md               # Chatbot welcome screen
├── init-db/
│   └── 01-init.sql           # Enables pgvector extension on DB init
├── docs/                     # Drop documents here for batch ingestion
├── scripts/
│   └── ingest.py             # CLI batch ingestion tool
└── app/
    ├── config.py             # Settings loaded from .env
    ├── main.py               # Chainlit entrypoint
    ├── llm/
    │   └── bedrock.py        # ChatBedrock (Claude) setup
    ├── rag/
    │   ├── embeddings.py     # Titan V2 embedding model
    │   ├── vector_store.py   # PGVectorStore connection
    │   ├── ingestion.py      # Document loading + indexing pipeline
    │   └── retriever.py      # LlamaIndex retriever factory
    └── agent/
        ├── state.py          # LangGraph AgentState
        ├── tools.py          # RAG + web search tools
        ├── nodes.py          # Agent node (LLM + tools)
        └── graph.py          # LangGraph compiled graph
```

---

## Configuration Reference

All settings are read from `.env` via `app/config.py`.

| Variable | Default | Description |
|---|---|---|
| `AWS_ACCESS_KEY_ID` | — | AWS access key ID |
| `AWS_SECRET_ACCESS_KEY` | — | AWS secret access key |
| `AWS_SESSION_TOKEN` | _(empty)_ | AWS session token — required for temporary credentials (IAM roles, SSO, STS) |
| `AWS_DEFAULT_REGION` | `us-east-1` | AWS region with Bedrock access |
| `BEDROCK_LLM_MODEL_ID` | `anthropic.claude-3-5-sonnet-20241022-v2:0` | Bedrock Claude model ID |
| `BEDROCK_EMBEDDING_MODEL_ID` | `amazon.titan-embed-text-v2:0` | Titan embedding model ID |
| `POSTGRES_USER` | `chatbot` | PostgreSQL username |
| `POSTGRES_PASSWORD` | — | PostgreSQL password |
| `POSTGRES_DB` | `chatbot_db` | PostgreSQL database name |
| `POSTGRES_HOST` | `localhost` | PostgreSQL host (auto-set to `postgres` in Docker) |
| `POSTGRES_PORT` | `5432` | PostgreSQL port |
| `POSTGRES_VECTOR_TABLE` | `document_embeddings` | pgvector table name prefix |
| `EMBEDDING_DIM` | `1024` | Embedding dimension (must match Titan V2) |
| `CHUNK_SIZE` | `512` | Document chunk size in tokens |
| `CHUNK_OVERLAP` | `64` | Overlap between chunks in tokens |
| `TOP_K` | `5` | Number of chunks retrieved per query |

---

## Common Commands

```bash
# Start all services
docker compose up --build

# Start in background
docker compose up -d --build

# View app logs
docker compose logs -f app

# Stop all services
docker compose down

# Stop and remove volumes (wipes the vector DB)
docker compose down -v

# Ingest documents from docs/ folder
docker compose exec app python scripts/ingest.py

# Open a psql shell to inspect the database
docker compose exec postgres psql -U chatbot -d chatbot_db
```

---

## How It Works

1. **User sends a message** via Chainlit
2. **LangGraph agent** receives the message and calls Claude on Bedrock
3. Claude decides which tool(s) to use:
   - `search_knowledge_base` — queries pgvector using Titan V2 embeddings, returns the most relevant document chunks
   - `search_web` — runs a DuckDuckGo search for live information
4. Tool results are fed back to Claude, which generates the final response
5. The response is **streamed token-by-token** back to the Chainlit UI
6. Conversation history is maintained per session for multi-turn dialogue

---

## Troubleshooting

**App fails to connect to PostgreSQL**
- Ensure the `postgres` container is healthy: `docker compose ps`
- Check that `POSTGRES_PASSWORD` matches in `.env`

**Bedrock `AccessDeniedException`**
- Verify model access is enabled in the [AWS Bedrock console](https://console.aws.amazon.com/bedrock/home#/modelaccess)
- Check that your IAM user/role has `bedrock:InvokeModel` permission

**Ingestion is slow**
- Titan V2 embedding calls are synchronous and rate-limited by AWS. Large document sets may take several minutes.

**`No relevant documents found` on every query**
- Make sure you've ingested documents first (Option A or B above)
- Verify the `data_document_embeddings` table exists: `docker compose exec postgres psql -U chatbot -d chatbot_db -c "\dt"`
