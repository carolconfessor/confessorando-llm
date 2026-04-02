# Confessorando Service

## Project Overview

RAG (Retrieval-Augmented Generation) chatbot — monorepo with a Python API and a React frontend.

## Structure

```
chatbot/
├── docker-compose.yml      # Infrastructure (PostgreSQL + pgvector)
├── api/                    # Python RAG service
│   ├── requirements.txt
│   ├── .env.example
│   ├── scripts/init.sql    # DB schema
│   ├── docs/               # Drop source documents here
│   └── src/
│       ├── config.py
│       ├── database/connection.py
│       ├── chunking/chunker.py
│       ├── embeddings/embedder.py
│       ├── pipeline/ingestion.py
│       └── retrieval/retriever.py
└── web/                    # React frontend (coming soon)
```

## Tech Stack

| Layer    | Technology                              |
| -------- | --------------------------------------- |
| API      | Python 3.10+                            |
| Frontend | React (TypeScript)                      |
| Vector DB | PostgreSQL 16 + pgvector               |
| Embeddings | OpenAI `text-embedding-3-small`      |

## Infrastructure

```bash
# Start the database from the root
docker compose up -d
```

## API Setup

```bash
cd api
cp .env.example .env       # fill in OPENAI_API_KEY

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run dev server (hot reload)
uvicorn main:app --reload --port 8000
```

## API Routes

| Method | Path                | Description                         |
| ------ | ------------------- | ----------------------------------- |
| GET    | `/health`           | Health check                        |
| POST   | `/documents/ingest` | Upload and ingest a PDF/DOCX/TXT    |
| POST   | `/search`           | Cosine similarity search over chunks |

Interactive docs available at `http://localhost:8000/docs`.

## API Environment Variables

| Variable            | Default                  | Description               |
| ------------------- | ------------------------ | ------------------------- |
| `OPENAI_API_KEY`    | —                        | Required                  |
| `EMBEDDING_MODEL`   | `text-embedding-3-small` | OpenAI embedding model    |
| `POSTGRES_HOST`     | `localhost`              |                           |
| `POSTGRES_PORT`     | `5432`                   |                           |
| `POSTGRES_USER`     | `chatbot`                |                           |
| `POSTGRES_PASSWORD` | `chatbot`                |                           |
| `POSTGRES_DB`       | `chatbot_db`             |                           |
| `CHUNK_SIZE`        | `500`                    | Tokens per chunk          |
| `CHUNK_OVERLAP`     | `50`                     | Overlap between chunks    |

## Database Schema

- `documents` — one row per ingested file
- `chunks` — one row per chunk with a `VECTOR(1536)` embedding column
- IVFFlat index on `chunks.embedding` for cosine search
