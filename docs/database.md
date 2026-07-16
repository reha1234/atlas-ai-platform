# Atlas Database Design

Atlas uses multiple data stores, each with a specific responsibility.

| Store | Technology | Purpose |
|---|---|---|
| PostgreSQL | Relational DB | Structured business data, chat history, analytics |
| ChromaDB | Vector DB | Document embeddings for RAG |
| Redis | In-memory cache | Response cache, Celery message broker |

---

## PostgreSQL

**Version:** 17  
**Database name:** `atlas_db`  
**Default user:** `atlas`  
**Init script:** `infrastructure/postgres/init.sql`  
**Migrations:** Alembic (`backend/migrations/`)

### Connection String

```
# Docker (internal)
postgresql://atlas:atlas123@postgres:5432/atlas_db

# Local development
postgresql://atlas:atlas123@localhost:5432/atlas_db
```

---

## Schema Overview

```mermaid
erDiagram
    CONVERSATIONS ||--o{ MESSAGES : contains
    DEPARTMENTS ||--o{ EMPLOYEES : "logical grouping"
    SALES }|--|| REGIONS : "grouped by"

    CONVERSATIONS {
        string id PK
        string title
        datetime created_at
    }

    MESSAGES {
        string id PK
        string conversation_id FK
        string role
        text content
        datetime created_at
    }

    EMPLOYEES {
        int id PK
        string name
        string department
        string position
        decimal salary
        date hire_date
        boolean is_active
    }

    DEPARTMENTS {
        int id PK
        string name UK
        decimal budget
        int headcount
    }

    SALES {
        int id PK
        string quarter
        int year
        decimal total_amount
        string region
    }
```

---

## Tables

### `conversations`

Stores chat sessions. Managed by Alembic migration.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PK | UUID string |
| `title` | VARCHAR(255) | NOT NULL | Conversation title |
| `created_at` | TIMESTAMP | NOT NULL | Creation time |

### `messages`

Stores individual chat messages. Cascade-deleted when parent conversation is removed.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PK | UUID string |
| `conversation_id` | VARCHAR | FK → conversations.id, ON DELETE CASCADE | Parent conversation |
| `role` | VARCHAR(20) | NOT NULL | `user` or `assistant` |
| `content` | TEXT | NOT NULL | Message body |
| `created_at` | TIMESTAMP | NOT NULL | Creation time |

### `employees`

HR analytics data — employee roster.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | SERIAL | PK | Auto-increment |
| `name` | VARCHAR(255) | NOT NULL | Full name |
| `department` | VARCHAR(100) | NOT NULL | Department name |
| `position` | VARCHAR(100) | NOT NULL | Job title |
| `salary` | DECIMAL(10,2) | NOT NULL | Annual salary (USD) |
| `hire_date` | DATE | NOT NULL | Date hired |
| `is_active` | BOOLEAN | DEFAULT TRUE | Employment status |

**Sample data:** 10 employees across 5 departments.

### `departments`

Department-level budget and headcount summary.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | SERIAL | PK | Auto-increment |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL | Department name |
| `budget` | DECIMAL(12,2) | NOT NULL | Annual budget (USD) |
| `headcount` | INTEGER | DEFAULT 0 | Planned headcount |

**Sample data:** Engineering, Marketing, Sales, HR, Finance.

### `sales`

Business sales/revenue data — Single Source of Truth for sales analytics.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | SERIAL | PK | Auto-increment |
| `quarter` | VARCHAR(10) | NOT NULL | Q1, Q2, Q3, Q4 |
| `year` | INTEGER | NOT NULL | e.g. 2026 |
| `total_amount` | DECIMAL(15,2) | NOT NULL | Revenue in IDR |
| `region` | VARCHAR(50) | NOT NULL | e.g. Jakarta, Surabaya |

**Sample data:**

| Quarter | Year | Region | Amount (IDR) |
|---|---|---|---|
| Q1 | 2026 | Jakarta | 45,200,000,000 |
| Q1 | 2026 | Surabaya | 23,100,000,000 |
| Q2 | 2026 | Jakarta | 48,900,000,000 |
| Q2 | 2026 | Surabaya | 25,700,000,000 |
| Q3 | 2026 | Jakarta | 52,100,000,000 |
| Q4 | 2026 | Jakarta | 58,300,000,000 |

**Example queries used by the AI chatbot:**

```sql
-- Total penjualan Q1 2026
SELECT SUM(total_amount) FROM sales WHERE quarter = 'Q1' AND year = 2026;
-- Result: 68,300,000,000

-- Breakdown per region
SELECT region, total_amount FROM sales WHERE quarter = 'Q1' AND year = 2026;
```

---

## Migrations (Alembic)

Chat tables are managed via Alembic. Analytics tables (`employees`, `departments`, `sales`) are created by `init.sql` on first PostgreSQL startup.

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

**Current migration:** `37a25f5ba71c` — creates `conversations` and `messages` tables.

---

## ChromaDB (Vector Store)

**Collection name:** `atlas_knowledge_base`  
**Distance metric:** Cosine similarity  
**Embedding model:** `all-MiniLM-L6-v2` (384 dimensions)

### Stored per chunk

| Field | Description |
|---|---|
| `id` | UUID |
| `document` | Chunk text content |
| `embedding` | 384-dim vector |
| `metadata.source` | Source filename (e.g. `hr_handbook.md`) |
| `metadata.heading` | Markdown section heading |

### Knowledge base source files

| File | Content |
|---|---|
| `hr_handbook.md` | HR policies, leave procedure (Section 3.2) |
| `sop_leave_policy.md` | SOP cuti tahunan, sakit, darurat |
| `sop_security.md` | Information security policy |
| `engineering_guidelines.md` | Engineering standards |
| `atlas_overview.md` | Platform overview |
| `architecture.md` | Technical architecture |

Ingestion runs automatically on backend startup. Manual re-ingest via `POST /knowledge/ingest`.

---

## Redis

Used for two purposes:

### 1. Response Cache

| Key pattern | TTL | Description |
|---|---|---|
| `chat:response:{hash}` | 300s | Cached LLM responses |
| `analytics:summary` | 600s | Cached HR analytics |
| `sales:{quarter}:{year}` | 600s | Cached sales data |

### 2. Celery Message Broker

Celery uses Redis as both broker and result backend for async tasks:

- `ingest_knowledge_base` — index Markdown into ChromaDB
- `clear_knowledge_base` — wipe ChromaDB collection

---

## Data Responsibilities

| Data Type | Store | Access Pattern |
|---|---|---|
| Chat history | PostgreSQL | CRUD via REST API |
| HR analytics | PostgreSQL | Read via `/analytics/*` + AI chat |
| Sales data | PostgreSQL | Read via `/analytics/sales/*` + AI chat |
| Document embeddings | ChromaDB | Vector similarity search (RAG) |
| Cached responses | Redis | Key-value get/set with TTL |
| Knowledge gaps log | File (`logs/knowledge_gaps.jsonl`) | Append-only JSONL |

---

## Reset Database

To reload `init.sql` sample data (required after schema changes):

```bash
docker compose down -v
docker compose up -d
```

The `-v` flag removes Docker volumes, causing PostgreSQL to re-run `init.sql` on next startup.
