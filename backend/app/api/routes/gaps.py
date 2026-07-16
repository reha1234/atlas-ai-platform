from fastapi import APIRouter

from app.services.gap_logger import GapLogger

router = APIRouter(prefix="/knowledge-gaps", tags=["Knowledge Gaps"])


@router.get(
    "/",
    summary="List recent unanswered or low-confidence questions",
)
def list_knowledge_gaps(limit: int = 50) -> dict:
    gaps = GapLogger.read_recent(limit=limit)
    return {"count": len(gaps), "gaps": gaps}
