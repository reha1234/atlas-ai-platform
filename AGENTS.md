# AGENTS.md

Configuration and workflow for AI Coding Agents used to build the Atlas platform.

See also: [CLAUDE.md](./CLAUDE.md) for detailed agent history and decisions.

---

## Agent Configuration

| Setting | Value |
|---|---|
| Primary Agent | Cursor / Windsurf Cascade |
| Model | Claude 3.5+ |
| Workflow | Stepwise mentoring with human verification |

## Project Constraints

When using an AI agent on this codebase, follow these rules:

1. **Backend:** Python 3.13, FastAPI, layered architecture (Routes → Service → Repository)
2. **Frontend:** Next.js 14 App Router, TailwindCSS, TypeScript
3. **LLM:** Groq API (Llama 3.3) — not OpenAI/Gemini unless explicitly changed
4. **Embeddings:** Sentence Transformers (local, all-MiniLM-L6-v2)
5. **Database:** PostgreSQL 17 with Alembic migrations
6. **Containerization:** All services must run via Docker Compose

## Agent Workflow

```
1. Read docs/architecture.md before making structural changes
2. Implement one layer at a time (Model → Repo → Schema → Service → Route)
3. Verify each step before proceeding
4. Run tests: pytest backend/tests/ -v
5. Test Docker: docker compose up -d
```

## Key Commands

```bash
# Backend dev
cd backend && uvicorn app.main:app --reload --port 8000

# Run tests
pytest backend/tests/ -v

# Docker full stack
docker compose up -d

# MCP server (local, stdio)
cd mcp-server && BACKEND_URL=http://localhost:8000 python server.py
```

## Directory Map for Agents

| Path | Purpose |
|---|---|
| `backend/app/api/routes/` | REST endpoints |
| `backend/app/services/` | Business logic |
| `backend/app/rag/` | RAG pipeline |
| `backend/knowledge_base/` | Markdown SOP/docs |
| `frontend/src/components/` | React UI |
| `mcp-server/` | MCP tool bridge |
| `infrastructure/` | Postgres init, Nginx, prod compose |
| `docs/architecture.md` | Technical design document |

## Do NOT

- Skip Alembic migrations for schema changes
- Hardcode API keys
- Put secrets in committed files
- Break the layered architecture pattern
- Remove Docker containerization
