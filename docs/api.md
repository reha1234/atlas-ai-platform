# Atlas API Reference

**Base URL (development):** `http://localhost:8000`  
**Interactive docs:** `http://localhost:8000/docs` (Swagger UI)  
**OpenAPI spec:** `http://localhost:8000/openapi.json`

All endpoints return JSON unless otherwise noted. Request bodies use `Content-Type: application/json`.

---

## Authentication

Currently no authentication is required. This is suitable for internal/demo deployment only. Production deployments should add JWT or API key middleware.

---

## System

### `GET /health`

Health check for the backend service.

**Response `200`:**

```json
{
  "status": "healthy",
  "application": "Atlas API",
  "environment": "development"
}
```

---

## Conversations

Manage chat sessions. Each conversation holds a title and a list of messages.

### `POST /conversations/`

Create a new conversation.

**Request body:**

| Field | Type | Required | Description |
|---|---|---|---|
| `title` | string | Yes | Conversation title (1–255 chars) |

**Example:**

```bash
curl -X POST http://localhost:8000/conversations/ \
  -H "Content-Type: application/json" \
  -d '{"title": "HR Policy Questions"}'
```

**Response `201`:**

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "HR Policy Questions",
  "created_at": "2026-07-16T10:00:00"
}
```

### `GET /conversations/`

List all conversations (paginated).

**Query parameters:**

| Param | Type | Default | Description |
|---|---|---|---|
| `skip` | int | 0 | Offset |
| `limit` | int | 100 | Max results |

**Response `200`:** Array of `ConversationResponse`.

### `GET /conversations/{conversation_id}`

Get a single conversation by ID.

**Response `200`:** `ConversationResponse`  
**Response `404`:** Conversation not found.

### `DELETE /conversations/{conversation_id}`

Delete a conversation and all its messages (cascade).

**Response `204`:** No content  
**Response `404`:** Conversation not found.

---

## Messages

### `POST /conversations/{conversation_id}/messages/`

Add a manual message to a conversation (without AI).

**Request body:**

| Field | Type | Required | Description |
|---|---|---|---|
| `role` | string | Yes | `user` or `assistant` |
| `content` | string | Yes | Message text |

**Response `201`:** `MessageResponse`  
**Response `404`:** Conversation not found.

### `GET /conversations/{conversation_id}/messages/`

List all messages in a conversation, ordered by creation time.

**Response `200`:** Array of `MessageResponse`.

---

## Chat (AI)

### `POST /conversations/{conversation_id}/chat/`

Send a user query and receive an AI-generated response. This is the main endpoint used by the frontend.

**AI pipeline (multi-step):**

1. Search internal knowledge base (RAG / ChromaDB)
2. Query PostgreSQL analytics (sales, employees)
3. Fallback to web search (DuckDuckGo) with external-source disclaimer
4. Helpful fallback with suggestions if all sources miss

**Request body:**

| Field | Type | Required | Description |
|---|---|---|---|
| `query` | string | Yes | User question |

**Example:**

```bash
curl -X POST http://localhost:8000/conversations/{id}/chat/ \
  -H "Content-Type: application/json" \
  -d '{"query": "Bagaimana prosedur pengajuan cuti?"}'
```

**Response `201`:** Array of 2 messages (user + assistant).

```json
[
  {
    "id": "...",
    "conversation_id": "...",
    "role": "user",
    "content": "Bagaimana prosedur pengajuan cuti?",
    "created_at": "2026-07-16T10:01:00"
  },
  {
    "id": "...",
    "conversation_id": "...",
    "role": "assistant",
    "content": "Berdasarkan HR Handbook Section 3.2...",
    "created_at": "2026-07-16T10:01:02"
  }
]
```

**Response `404`:** Conversation not found  
**Response `503`:** LLM service error (check `GROQ_API_KEY`)

---

## Knowledge Base

### `POST /knowledge/search`

Search the internal knowledge base using RAG vector retrieval (no LLM).

**Request body:**

```json
{ "query": "prosedur cuti" }
```

**Response `200`:**

```json
{
  "query": "prosedur cuti",
  "results": [
    {
      "content": "## 3.2 Leave Request Procedure...",
      "source": "hr_handbook.md",
      "score": 0.72
    }
  ]
}
```

### `POST /knowledge/ingest`

Trigger async ingestion of Markdown files into ChromaDB via Celery worker.

**Request body:**

```json
{ "directory": "knowledge_base" }
```

**Response `200`:**

```json
{
  "task_id": "celery-task-uuid",
  "status": "queued",
  "message": "Ingestion queued for directory: knowledge_base"
}
```

### `POST /knowledge/clear`

Clear all documents from ChromaDB (async via Celery).

**Response `200`:** Same shape as ingest response.

---

## Analytics (PostgreSQL)

Business data sourced from PostgreSQL — the Single Source of Truth for analytics.

### `GET /analytics/summary`

Company-wide HR analytics summary (cached in Redis for 10 minutes).

**Response `200`:**

```json
{
  "total_employees": 10,
  "total_departments": 5,
  "total_budget": 1400000.0,
  "avg_salary": 72500.0,
  "departments": [
    {
      "name": "Engineering",
      "headcount": 3,
      "budget": 500000.0,
      "avg_salary": 80000.0
    }
  ]
}
```

### `GET /analytics/departments/{department}/employees`

List employees in a department.

**Example:** `GET /analytics/departments/Engineering/employees`

**Response `200`:**

```json
[
  {
    "id": 1,
    "name": "Alice Johnson",
    "position": "Senior Engineer",
    "salary": 95000.0,
    "hire_date": "2022-01-15"
  }
]
```

**Response `404`:** No employees in department.

### `GET /analytics/sales/{quarter}/{year}`

Get sales/revenue data for a specific quarter.

**Example:** `GET /analytics/sales/Q1/2026`

**Response `200`:**

```json
{
  "quarter": "Q1",
  "year": 2026,
  "total_amount": 68300000000.0,
  "regions": [
    { "region": "Jakarta", "total_amount": 45200000000.0 },
    { "region": "Surabaya", "total_amount": 23100000000.0 }
  ]
}
```

---

## Web Search

### `POST /search/`

Search the web via DuckDuckGo for external knowledge.

**Request body:**

```json
{ "query": "berita AI terbaru" }
```

**Response `200`:**

```json
{
  "query": "berita AI terbaru",
  "results": [
    {
      "title": "AI News Today",
      "body": "Summary of latest AI developments...",
      "href": "https://example.com/article"
    }
  ]
}
```

**Response `404`:** No results found.

---

## Knowledge Gaps

### `GET /knowledge-gaps/`

List recent questions that could not be answered from internal sources. Used for knowledge management improvement.

**Query parameters:**

| Param | Type | Default | Description |
|---|---|---|---|
| `limit` | int | 50 | Max entries to return |

**Response `200`:**

```json
{
  "count": 2,
  "gaps": [
    {
      "question": "Berapa KPI marketing 2027?",
      "timestamp": "2026-07-16T10:05:00+00:00",
      "intent": "database_query",
      "rag_confidence": 0.12,
      "had_db_data": false,
      "had_web_data": false,
      "sources_tried": ["knowledge_base(miss)", "postgresql(miss)", "web_search(miss)"]
    }
  ]
}
```

---

## Error Responses

| Status | Meaning |
|---|---|
| `400` | Validation error (invalid request body) |
| `404` | Resource not found |
| `422` | Unprocessable entity (Pydantic validation) |
| `503` | LLM service unavailable |

**Error body format:**

```json
{
  "detail": "Conversation not found"
}
```

---

## Data Models

### ConversationResponse

| Field | Type | Description |
|---|---|---|
| `id` | string (UUID) | Unique identifier |
| `title` | string | Conversation title |
| `created_at` | datetime | Creation timestamp |

### MessageResponse

| Field | Type | Description |
|---|---|---|
| `id` | string (UUID) | Unique identifier |
| `conversation_id` | string | Parent conversation |
| `role` | string | `user` or `assistant` |
| `content` | string | Message text |
| `created_at` | datetime | Creation timestamp |

---

## MCP Server Tools

The MCP server (`mcp-server/`) exposes these backend capabilities as MCP tools for external AI agents:

| MCP Tool | Maps to API |
|---|---|
| `search_knowledge` | `POST /knowledge/search` |
| `get_analytics_summary` | `GET /analytics/summary` |
| `get_department_employees` | `GET /analytics/departments/{dept}/employees` |
| `get_sales_quarter` | `GET /analytics/sales/{quarter}/{year}` |
| `web_search` | `POST /search/` |
| `health_check` | `GET /health` |
