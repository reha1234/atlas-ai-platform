import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analytics as analytics_router
from app.api.routes import conversation as conversation_router
from app.api.routes import gaps as gaps_router
from app.api.routes import knowledge as knowledge_router
from app.api.routes import message as message_router
from app.api.routes import search as search_router
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.db.analytics_seed import ensure_analytics_tables
    from app.rag.rag_pipeline import RAGPipeline

    try:
        analytics_stats = ensure_analytics_tables()
        logger.info("Analytics tables: %s", analytics_stats)
    except Exception as exc:
        logger.error("Analytics initialization failed: %s", exc)

    try:
        pipeline = RAGPipeline()
        existing = pipeline.vector_store.count()
        if existing == 0:
            count = pipeline.ingest_directory("knowledge_base")
            logger.info("Knowledge base ingested: %d chunks", count)
        else:
            logger.info(
                "Knowledge base already indexed: %d chunks — re-ingesting with refresh",
                existing,
            )
            count = pipeline.ingest_directory("knowledge_base", refresh=True)
            logger.info("Knowledge base refreshed: %d chunks", count)
    except Exception as exc:
        logger.warning("Knowledge base ingestion skipped: %s", exc)

    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(conversation_router.router)
app.include_router(message_router.router)
app.include_router(message_router.chat_router)
app.include_router(search_router.router)
app.include_router(analytics_router.router)
app.include_router(knowledge_router.router)
app.include_router(gaps_router.router)


@app.get("/health", tags=["System"])
def health():
    from app.db.database import SessionLocal
    from app.models.analytics import Department, Employee, Sales

    analytics_status = "unknown"
    try:
        db = SessionLocal()
        analytics_status = {
            "departments": db.query(Department).count(),
            "employees": db.query(Employee).count(),
            "sales": db.query(Sales).count(),
        }
        db.close()
    except Exception as exc:
        analytics_status = f"error: {exc}"

    return {
        "status": "healthy",
        "application": settings.app_name,
        "environment": settings.app_env,
        "analytics": analytics_status,
    }