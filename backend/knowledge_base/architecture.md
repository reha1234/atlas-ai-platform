# Architecture Documentation

## System Components

### Backend (FastAPI)

The backend is built with FastAPI, providing a RESTful API for all
platform features. It uses SQLAlchemy as the ORM and Alembic for
database migrations.

### Frontend (Next.js)

The frontend is a Next.js application that provides a modern chat
interface for users to interact with the AI.

### PostgreSQL

PostgreSQL serves as the primary relational database. It stores
conversations, messages, and user data.

### ChromaDB

ChromaDB is the vector database used for storing document embeddings.
It enables fast similarity search for the RAG pipeline.

### Redis

Redis is used as a message broker for Celery workers and as a cache
layer for frequently accessed data.

## Data Flow

User sends a message through the frontend. The backend receives the
message, retrieves relevant context from ChromaDB via the RAG pipeline,
then sends the context and question to the LLM. The LLM generates a
response which is returned to the user and stored in PostgreSQL.
