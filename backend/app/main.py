import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analytics as analytics_router
from app.api.routes import conversation as conversation_router
from app.api.routes import knowledge as knowledge_router
from app.api.routes import message as message_router
from app.api.routes import search as search_router
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.rag.rag_pipeline import RAGPipeline

    try:
        pipeline = RAGPipeline()
        count = pipeline.ingest_directory("knowledge_base")
        logger.info("Knowledge base ingested: %d chunks", count)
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


@app.get("/health", tags=["System"])
def health():
    return {
        "status": "healthy",
        "application": settings.app_name,
        "environment": settings.app_env,
    }