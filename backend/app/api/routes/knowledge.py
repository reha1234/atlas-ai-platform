from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.rag.rag_pipeline import RAGPipeline
from app.worker.celery_app import ingest_knowledge_base, clear_knowledge_base

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base"])


class IngestRequest(BaseModel):
    directory: str = "knowledge_base"


class IngestResponse(BaseModel):
    task_id: str
    status: str
    message: str


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)


class KnowledgeSearchResult(BaseModel):
    content: str
    source: str
    score: float


class KnowledgeSearchResponse(BaseModel):
    query: str
    results: list[KnowledgeSearchResult]


@router.post(
    "/ingest",
    response_model=IngestResponse,
    summary="Trigger async knowledge base ingestion via Celery worker",
)
def trigger_ingestion(data: IngestRequest) -> IngestResponse:
    task = ingest_knowledge_base.delay(data.directory)
    return IngestResponse(
        task_id=task.id,
        status="queued",
        message=f"Ingestion queued for directory: {data.directory}",
    )


@router.post(
    "/clear",
    response_model=IngestResponse,
    summary="Clear all documents from ChromaDB",
)
def trigger_clear() -> IngestResponse:
    task = clear_knowledge_base.delay()
    return IngestResponse(
        task_id=task.id,
        status="queued",
        message="Clear knowledge base queued",
    )


@router.post(
    "/search",
    response_model=KnowledgeSearchResponse,
    summary="Search knowledge base using RAG vector retrieval",
)
def search_knowledge(data: KnowledgeSearchRequest) -> KnowledgeSearchResponse:
    pipeline = RAGPipeline()
    results = pipeline.retrieve(data.query, n_results=5)
    return KnowledgeSearchResponse(
        query=data.query,
        results=[
            KnowledgeSearchResult(
                content=r.content,
                source=r.source,
                score=r.score,
            )
            for r in results
        ],
    )
