# RAG Chatbot

This assistant is powered by:
- **AWS Bedrock / Anthropic Claude** for responses
- **Amazon Titan Embeddings V2** for document search
- **PostgreSQL + pgvector** for the knowledge base
- **DuckDuckGo** for live web search

## How to use

1. **Upload documents** at the start of the conversation to add them to the knowledge base
2. **Ask questions** about your documents — the assistant will search the knowledge base automatically
3. **Ask about current events** — the assistant will search the web when needed

You can drop new documents into the `docs/` folder and run `python scripts/ingest.py` to pre-load them.
