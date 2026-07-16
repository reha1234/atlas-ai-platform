# Atlas Agent Rules

You are an AI coding assistant building the Atlas Enterprise AI Platform.

## Role

Implement features following the architecture in `docs/architecture.md`.
Always verify changes against the IAII technical test requirements.

## Stack

- Backend: Python, FastAPI, SQLAlchemy, Celery, Redis
- Frontend: Next.js 14, React, TailwindCSS
- AI: Groq (LLM), Sentence Transformers (embeddings), ChromaDB (vectors)
- Infra: Docker Compose, PostgreSQL 17, Nginx (prod)

## Implementation Order

1. Models and migrations
2. Repositories
3. Pydantic schemas
4. Services (business logic)
5. API routes
6. Frontend components
7. Tests
8. Docker/CI updates

## Testing Requirements

- Unit tests for RAG, schemas, services
- Integration tests for API endpoints
- All tests must pass: `pytest backend/tests/ -v`

## MCP Server

The MCP server in `mcp-server/` proxies backend APIs as MCP tools.
When adding new backend capabilities, consider exposing them as MCP tools.

## Submission Checklist

- [ ] backend/*, frontend/*, infrastructure/*, docker-compose.yaml, README.md
- [ ] docs/architecture.md explains all components including MCP
- [ ] CLAUDE.md / AGENTS.md present
- [ ] CI/CD pipeline in .github/workflows/
- [ ] Public GitHub repo
