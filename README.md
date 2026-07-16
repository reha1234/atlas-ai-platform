# Atlas — Enterprise AI Knowledge & Analytics Platform

Platform AI chatbot internal perusahaan dengan RAG (Retrieval Augmented Generation), knowledge base dari Markdown, analytics PostgreSQL, web search, dan MCP Server.

**Repository:** https://github.com/reha1234/atlas-ai-platform

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy, Alembic, Celery |
| Frontend | Next.js 14, React, TailwindCSS, TypeScript |
| Database | PostgreSQL 17 |
| Vector DB | ChromaDB |
| Cache/Broker | Redis 8 |
| LLM | Groq API (Llama 3.3 70B) |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| Web Search | DuckDuckGo |
| MCP Server | Python MCP SDK (stdio transport) |
| CI/CD | GitHub Actions → GHCR |
| Containerization | Docker, Docker Compose |

## Architecture

```
User → Next.js Frontend → FastAPI Backend
                              ├── PostgreSQL (conversations, analytics)
                              ├── ChromaDB (document embeddings)
                              ├── Redis (cache + Celery broker)
                              ├── Celery Worker (async KB ingestion)
                              └── RAG Pipeline → Groq LLM

External AI Agent → MCP Server → FastAPI Backend (same APIs)
```

See [docs/architecture.md](./docs/architecture.md) for full technical design. Additional docs: [API](./docs/api.md) · [Database](./docs/database.md) · [Deployment](./docs/deployment.md)

## Project Structure

```
atlas/
├── backend/               # FastAPI REST API + RAG pipeline
├── frontend/              # Next.js chat UI
├── mcp-server/            # MCP tool bridge for external AI agents
├── infrastructure/        # Postgres init, Nginx, prod compose
├── docs/                  # Architecture, API, database, deployment docs
├── .github/workflows/     # CI/CD pipeline
├── docker-compose.yaml
├── README.md
├── CLAUDE.md
└── AGENTS.md
```

## Prerequisites

- Docker & Docker Compose
- Groq API key (free tier: https://console.groq.com)
- Python 3.13+ (local dev)
- Node.js 20+ (local frontend dev)

## Quick Start (Docker)

```bash
git clone https://github.com/reha1234/atlas-ai-platform.git
cd atlas-ai-platform

# Copy and configure environment
cp backend/.env.example backend/.env
# Edit backend/.env — set GROQ_API_KEY=your_key_here

# Start all services (migration + KB ingest run automatically)
docker compose up -d

# Access
# Frontend:  http://localhost:3000
# Backend:   http://localhost:8000
# API Docs:  http://localhost:8000/docs
```

## Local Development

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

docker compose up -d postgres redis chromadb
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

### MCP Server

```bash
cd mcp-server
pip install -r requirements.txt
BACKEND_URL=http://localhost:8000 python server.py
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/conversations/` | Create conversation |
| GET | `/conversations/` | List conversations |
| GET | `/conversations/{id}` | Get conversation |
| DELETE | `/conversations/{id}` | Delete conversation |
| POST | `/conversations/{id}/messages/` | Add message |
| GET | `/conversations/{id}/messages/` | List messages |
| POST | `/conversations/{id}/chat/` | AI chat (RAG + analytics + web) |
| POST | `/search/` | Web search (DuckDuckGo) |
| GET | `/analytics/summary` | Company analytics summary |
| GET | `/analytics/departments/{dept}/employees` | Employees by department |
| POST | `/knowledge/ingest` | Async KB ingestion (Celery) |
| POST | `/knowledge/search` | RAG knowledge search |
| POST | `/knowledge/clear` | Clear ChromaDB |

## Docker Services

| Service | Container | Port |
|---|---|---|
| PostgreSQL | atlas-postgres | 5432 |
| Redis | atlas-redis | 6379 |
| ChromaDB | atlas-chromadb | 8001 |
| Backend | atlas-backend | 8000 |
| Frontend | atlas-frontend | 3000 |
| Celery Worker | atlas-worker | — |
| MCP Server | atlas-mcp-server | stdio |

## Environment Variables

### Backend (`backend/.env`)

| Variable | Description | Required |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `REDIS_URL` | Redis connection string | Yes |
| `GROQ_API_KEY` | Groq API key for LLM | Yes |
| `GROQ_MODEL` | Model name | No (default: llama-3.3-70b-versatile) |
| `CHROMA_HOST` | ChromaDB URL | Yes |

See [backend/.env.example](./backend/.env.example) for full list.

## CI/CD

GitHub Actions pipeline (`.github/workflows/ci.yml`):

1. **Unit Tests** — RAG, schemas, web search
2. **Integration Tests** — API endpoints with PostgreSQL + Redis
3. **Build** — Docker images pushed to GHCR
4. **Release** — Auto-tag and GitHub Release on main branch

## AI Coding Agent Usage

Built using **Cursor / Windsurf Cascade** as pair-programming assistant with stepwise verification.

- **Architecture:** Agent generated initial design; developer chose Groq, Sentence Transformers, DuckDuckGo
- **Backend:** Layer-by-layer implementation with human review at each step
- **RAG Pipeline:** Agent built loader/chunker/embedder/store; developer verified retrieval quality
- **Frontend:** Agent scaffolded Next.js chat UI
- **Infrastructure:** Docker, CI/CD, MCP server

See [CLAUDE.md](./CLAUDE.md) and [AGENTS.md](./AGENTS.md) for agent configuration.

## License

MIT

## Knowledge Gaps & Improvement

Atlas tracks questions that could not be answered from internal sources in `logs/knowledge_gaps.jsonl`.

View recent gaps via API:
```
GET /knowledge-gaps/
```

### Roadmap Improvement
- [ ] Integrasi ERP untuk real-time sales data
- [ ] Expand HR Handbook dengan prosedur cuti lengkap per departemen
- [ ] Web search enhancement dengan dedicated search API
- [ ] Dashboard knowledge gap analytics untuk tim HR/KM
