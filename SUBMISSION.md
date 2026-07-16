# IAII Software Engineer Test — Submission

**Candidate:** Mahmuda Areha  
**Project:** Atlas — Enterprise AI Knowledge & Analytics Platform  
**Date:** July 2026

---

## GitHub Repository

https://github.com/reha1234/atlas-ai-platform

## Architecture Document

See `docs/architecture.md` in the repository (also included in this ZIP as PDF/Markdown).

## Quick Verification

```bash
git clone https://github.com/reha1234/atlas-ai-platform.git
cd atlas-ai-platform
cp backend/.env.example backend/.env
# Set GROQ_API_KEY in backend/.env
docker compose up -d
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

## Components Implemented

| Component | Status |
|---|---|
| Web Frontend (Next.js) | Done |
| Backend API (FastAPI) | Done |
| Database (PostgreSQL) | Done |
| RAG Knowledge Base | Done |
| Web Search | Done |
| PostgreSQL Analytics | Done |
| Async Worker (Celery) | Done |
| Cache (Redis) | Done |
| MCP Server | Done |
| CI/CD (GitHub Actions) | Done |
| Docker Compose | Done |

## AI Coding Agent

- Configuration: `CLAUDE.md`, `AGENTS.md`, `.agents/atlas-agent.md`
- Tool used: Cursor / Windsurf Cascade
