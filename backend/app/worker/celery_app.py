from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "atlas",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)


@celery_app.task(name="ingest_knowledge_base")
def ingest_knowledge_base(directory: str = "knowledge_base") -> dict:
    """Async task: ingest Markdown files into ChromaDB.

    This runs in the Celery worker process so it doesn't
    block the API response.
    """
    from app.rag.rag_pipeline import RAGPipeline

    pipeline = RAGPipeline()
    count = pipeline.ingest_directory(directory)

    return {
        "status": "completed",
        "chunks_stored": count,
        "directory": directory,
    }


@celery_app.task(name="clear_knowledge_base")
def clear_knowledge_base() -> dict:
    """Async task: clear all documents from ChromaDB."""
    from app.rag.vector_store import VectorStore

    store = VectorStore()
    store.clear()

    return {"status": "completed", "message": "Knowledge base cleared"}
