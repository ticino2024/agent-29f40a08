# Kanban Intelligence Platform

LangChain-powered FastAPI backend providing kanban task management, collaboration workflows, streaming notifications, and an AI copilot that reasons over projects, boards, and analytics.

## Highlights
- **FastAPI + PostgreSQL** backend with async SQLAlchemy models for users, teams, projects, boards, columns, tasks, and notifications.
- **JWT authentication & authorization** with role-aware helper dependencies.
- **Real-time collaboration** via SSE notification streams plus Kanban CRUD APIs.
- **LangChain agent** featuring tool/function calling, RAG (Chroma vector store), configurable LLM providers (OpenAI GPT-4 or Anthropic Claude), persistent memory, and streaming responses.
- **Environment-driven configuration** using `pydantic-settings`, structured logging, and document ingestion pipeline.
- **Comprehensive tests** built with `pytest`/`httpx` to cover auth, task workflows, and agent invocation with mocked LLMs.
- **Dockerized deployment** with `docker-compose` for the API and PostgreSQL.

## Quick Start

```bash
cp .env.example .env  # update secrets & API keys
python -m venv .venv && source .venv/bin/activate
pip install --upgrade pip && pip install -e .
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` for OpenAPI/Swagger.

## Configuration
Key environment variables (see `.env.example`):

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | Async SQLAlchemy URL (PostgreSQL recommended) |
| `SYNC_DATABASE_URL_OVERRIDE` | Sync URL for tooling/tests |
| `SECRET_KEY` | JWT signing secret (32+ chars) |
| `LLM_PROVIDER` | `openai` or `anthropic` |
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | Provider credentials |
| `VECTOR_STORE_PATH` | Chroma persistence directory |

## Docker

```bash
docker-compose up --build
```

The stack exposes FastAPI on `:8000` and PostgreSQL on `:5432`.

## Testing

```bash
pytest
```

Tests run against a sqlite database and mock the LLM to validate the agent pipeline without external calls.

## Project Structure

```
app/
  api/               FastAPI routers
  agent/             LangChain prompt & tools
  core/              Settings, logging, security
  crud/              Persistence helpers
  db/                Base models & session
  models/            SQLAlchemy ORM entities
  schemas/           Pydantic models
  services/          Agent, analytics, rag, notifications
  main.py            FastAPI entrypoint
knowledge_base/      Seed documents for RAG
storage/vectorstore  Chroma persistence
tests/               pytest suite
```

## Agent Usage
1. Authenticate via `/api/v1/auth/login` to obtain a bearer token.
2. Populate projects/boards/tasks via the CRUD endpoints.
3. POST to `/api/v1/agent/stream` (SSE) or `/api/v1/agent/invoke` with:

```json
{
  "prompt": "Summarize blockers on Project Phoenix",
  "conversation_id": null
}
```

The agent will:
- Retrieve analytics & tasks through LangChain tools
- Pull context from the Chroma vector store
- Maintain conversation memory in PostgreSQL
- Stream tokens back to the client

## Notifications
- Create tasks with an `assignee_id` to trigger both persisted and streaming notifications.
- Subscribe to `/api/v1/notifications/stream` using SSE to receive real-time events.

## Extensibility
- Add new LangChain tools by extending `app/agent/tools.py`.
- Plug additional RAG sources via `app/services/rag.py`.
- Introduce new analytics in `app/services/analytics.py` and expose via the agent toolset.

---
Built for the "task management application with kanban boards, team collaboration features, real-time notifications, and project analytics dashboard" contract.
