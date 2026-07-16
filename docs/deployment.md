# Atlas Deployment Guide

This guide covers local development, Docker Compose deployment, production setup, and CI/CD.

---

## Prerequisites

| Tool | Version | Purpose |
|---|---|---|
| Docker | 24+ | Container runtime |
| Docker Compose | v2+ | Multi-service orchestration |
| Groq API Key | — | LLM inference ([console.groq.com](https://console.groq.com)) |
| Python | 3.13+ | Local backend development (optional) |
| Node.js | 20+ | Local frontend development (optional) |

---

## Quick Start (Docker)

```bash
git clone https://github.com/reha1234/atlas-ai-platform.git
cd atlas-ai-platform

# Configure environment
cp backend/.env.example backend/.env
# Edit backend/.env — set GROQ_API_KEY=your_key_here

# Start all services
docker compose up -d --build

# Verify
docker compose ps
```

**Access points:**

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |
| ChromaDB | http://localhost:8001 |

First startup takes 2–3 minutes (downloads embedding model ~90MB).

---

## Docker Services

Defined in `docker-compose.yaml`:

| Service | Container | Port | Image |
|---|---|---|---|
| `postgres` | atlas-postgres | 5432 | postgres:17 |
| `redis` | atlas-redis | 6379 | redis:8 |
| `chromadb` | atlas-chromadb | 8001 | chromadb/chroma:latest |
| `backend` | atlas-backend | 8000 | Built from `./backend` |
| `worker` | atlas-worker | — | Built from `./backend` |
| `frontend` | atlas-frontend | 3000 | Built from `./frontend` |
| `mcp-server` | atlas-mcp-server | stdio | Built from `./mcp-server` |

### Startup sequence

```
postgres (healthcheck) → redis, chromadb
    → backend (alembic migrate + uvicorn + KB ingest)
        → worker (celery), frontend, mcp-server
```

### Volumes

| Volume | Purpose |
|---|---|
| `postgres_data` | PostgreSQL persistent storage |
| `chroma_data` | ChromaDB vector index |

### Bind mounts

| Host path | Container path | Purpose |
|---|---|---|
| `./backend/knowledge_base` | `/app/knowledge_base` | Markdown source files |
| `./infrastructure/postgres/init.sql` | `/docker-entrypoint-initdb.d/init.sql` | Analytics seed data |

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `DATABASE_URL` | Yes | — | PostgreSQL connection string |
| `REDIS_URL` | Yes | `redis://localhost:6379` | Redis connection |
| `GROQ_API_KEY` | Yes | — | Groq API key for LLM |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | LLM model name |
| `CHROMA_HOST` | Yes | `http://localhost:8001` | ChromaDB URL |
| `APP_NAME` | No | `Atlas API` | Application name |
| `APP_ENV` | No | `development` | Environment label |

Docker Compose overrides `DATABASE_URL`, `REDIS_URL`, and `CHROMA_HOST` for container networking.

### Frontend

| Variable | Required | Default | Description |
|---|---|---|---|
| `NEXT_PUBLIC_API_URL` | Yes | `http://localhost:8000` | Backend API URL |

---

## Local Development (Without Docker)

### 1. Start infrastructure only

```bash
docker compose up -d postgres redis chromadb
```

### 2. Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env with GROQ_API_KEY

alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

### 4. Celery Worker (optional)

```bash
cd backend
celery -A app.worker.celery_app worker --loglevel=info
```

### 5. MCP Server (optional)

```bash
cd mcp-server
pip install -r requirements.txt
BACKEND_URL=http://localhost:8000 python server.py
```

---

## Production Deployment

Production configuration is in `infrastructure/docker-compose.prod.yml` with Nginx reverse proxy.

### Architecture

```
Internet → Nginx (:80)
              ├── /api/*  → Backend (:8000)
              └── /*      → Frontend (:3000)
```

### Deploy

```bash
cd infrastructure
docker compose -f docker-compose.prod.yml up -d --build
```

**Nginx config:** `infrastructure/nginx/nginx.conf`

- `/api/` routes are proxied to the FastAPI backend
- All other routes go to the Next.js frontend
- WebSocket support enabled for Next.js HMR

### Production checklist

- [ ] Set strong PostgreSQL password (change `atlas123`)
- [ ] Set `GROQ_API_KEY` in `backend/.env`
- [ ] Set `APP_ENV=production`
- [ ] Configure HTTPS/TLS (add cert to Nginx or use a load balancer)
- [ ] Restrict CORS origins in `backend/app/main.py`
- [ ] Add authentication middleware
- [ ] Set up log aggregation
- [ ] Configure backup for `postgres_data` volume

---

## CI/CD Pipeline

Defined in `.github/workflows/ci.yml`. Triggers on push/PR to `main` and `develop`.

### Pipeline stages

```
unit-test → integration-test → build → release (main only)
```

| Job | What it does |
|---|---|
| **Unit Tests** | pytest: RAG, schemas, web search, intent, fallback, gap logger |
| **Integration Tests** | API tests with PostgreSQL + Redis services |
| **Build** | Docker images for backend, frontend, mcp-server |
| **Release** | Auto-tag `v1.0.{run_number}`, push to GHCR, create GitHub Release |

### Container registry

Images pushed to GitHub Container Registry (GHCR):

```
ghcr.io/reha1234/atlas-ai-platform/backend:latest
ghcr.io/reha1234/atlas-ai-platform/frontend:latest
ghcr.io/reha1234/atlas-ai-platform/mcp-server:latest
```

---

## Common Operations

### View logs

```bash
docker logs atlas-backend -f
docker logs atlas-worker -f
docker logs atlas-frontend -f
```

### Restart a single service

```bash
docker compose restart backend
```

### Rebuild after code changes

```bash
docker compose up -d --build backend frontend
```

### Reset all data (fresh start)

```bash
docker compose down -v
docker compose up -d --build
```

This removes PostgreSQL and ChromaDB volumes, re-runs `init.sql`, and re-indexes the knowledge base.

### Run database migrations manually

```bash
docker exec atlas-backend alembic upgrade head
```

### Check knowledge base status

```bash
curl http://localhost:8000/knowledge/search \
  -H "Content-Type: application/json" \
  -d '{"query": "prosedur cuti"}'
```

### Check knowledge gaps

```bash
curl http://localhost:8000/knowledge-gaps/
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| Chat returns 503 | Check `GROQ_API_KEY` in `backend/.env` |
| Analytics returns empty | Run `docker compose down -v` to reload `init.sql` |
| RAG not finding documents | Check `docker logs atlas-backend` for ingestion count; verify ChromaDB is running |
| Web search returns nothing | DuckDuckGo may rate-limit; retry or check network from container |
| Frontend can't reach API | Verify `NEXT_PUBLIC_API_URL` matches backend URL |
| Celery tasks not running | Check `docker logs atlas-worker`; verify Redis is up |
| ChromaDB connection error | Verify `CHROMA_HOST` — use `http://chromadb:8000` inside Docker, `http://localhost:8001` locally |

---

## Monitoring Endpoints

| Endpoint | Purpose |
|---|---|
| `GET /health` | Backend health check |
| `GET /knowledge-gaps/` | Unanswered questions log |
| `GET /docs` | Interactive API documentation |

---

## Related Documentation

- [Architecture Design](./architecture.md)
- [API Reference](./api.md)
- [Database Design](./database.md)
