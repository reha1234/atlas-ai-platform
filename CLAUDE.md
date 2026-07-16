# CLAUDE.md / AGENTS.md

## AI Coding Agent Configuration for Atlas Platform

This document describes how AI Coding Agents are used to build the Atlas platform.

---

## Agent: Windsurf Cascade

**Tool:** Windsurf IDE with Cascade AI Assistant
**Model:** Claude 3.5+ (via Windsurf)

### How the AI Agent was used

The Atlas platform was built using Windsurf Cascade as a pair-programming assistant. The approach was **stepwise mentoring**, where the AI agent guided implementation while the developer made architectural decisions and verified each step.

### Workflow

1. **Architecture Design**
   - Agent generated the initial architecture document based on requirements
   - Developer reviewed and adjusted component choices (e.g., choosing Sentence Transformers over OpenAI for embeddings, Gemini for LLM)

2. **Backend Development (Step-by-Step)**
   - Agent implemented each layer sequentially: Models → Repositories → Schemas → Services → API Routes
   - Developer verified imports, tested endpoints, and debugged issues (e.g., Alembic PostgreSQL connection conflict with local service)
   - Agent provided explanations for each technical decision at every step

3. **RAG Pipeline**
   - Agent implemented Document Loader, Chunker, Embedder, Vector Store, and Pipeline orchestrator
   - Developer chose Sentence Transformers (all-MiniLM-L6-v2) as the embedding model
   - Agent created test scripts and verified end-to-end ingestion + retrieval

4. **Frontend Development**
   - Agent scaffolded Next.js 14 with App Router, TailwindCSS, and component architecture
   - Agent implemented Sidebar, ChatArea, and API client
   - Developer tested UI and reported issues (e.g., input field disabled state) for agent to fix

5. **Integration & Docker**
   - Agent connected Gemini LLM with RAG context and web search fallback
   - Agent created Dockerfiles, docker-compose, and production infrastructure with Nginx

### Key Decisions Made by Developer

- **Embedding provider:** Sentence Transformers (local, free) over OpenAI
- **LLM provider:** Groq (Llama 3.3 70B) for fast, cost-effective inference
- **Web search:** DuckDuckGo (no API key required) over Tavily/SerpAPI
- **MCP Server:** Exposes backend tools via Model Context Protocol for external AI agents
- **Frontend framework:** Next.js 14 with App Router
- **Database:** PostgreSQL 17 with SQLAlchemy ORM + Alembic migrations
- **Architecture pattern:** Repository → Service → API (layered)

### Commands Used with Agent

```
# Backend
"Implement repository layer with generic and specific repositories"
"Implement service layer with business logic and schema transformations"
"Implement REST API routes for conversations and messages"
"Build RAG pipeline with Sentence Transformers embeddings"

# Frontend
"Build Next.js frontend with chat UI"
"Fix input field - can't type in textarea"

# Infrastructure
"Add backend and frontend to docker-compose"
"Create infrastructure folder with nginx and postgres init"
```

### Lessons Learned

- AI agents excel at scaffolding and boilerplate but require human oversight for architecture decisions
- Step-by-step verification at each layer prevents cascading bugs
- Agent-generated test scripts are valuable for quick validation
- Understanding every line of AI-generated code is critical for review sessions
