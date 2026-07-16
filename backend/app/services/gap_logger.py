import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from app.services.intent_service import QueryIntent

logger = logging.getLogger(__name__)

GAPS_FILE = Path("logs/knowledge_gaps.jsonl")


class GapLogger:
    """Track unanswered or low-confidence questions for knowledge improvement."""

    @staticmethod
    def log(
        question: str,
        intent: QueryIntent,
        rag_confidence: float = 0.0,
        had_db_data: bool = False,
        had_web_data: bool = False,
        sources_tried: list[str] | None = None,
    ) -> None:
        entry = {
            "question": question,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "intent": intent.value,
            "rag_confidence": round(rag_confidence, 3),
            "had_db_data": had_db_data,
            "had_web_data": had_web_data,
            "sources_tried": sources_tried or [],
        }

        GAPS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with GAPS_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

        logger.info(
            "Knowledge gap logged: intent=%s question=%s",
            intent.value,
            question[:80],
        )

    @staticmethod
    def read_recent(limit: int = 50) -> list[dict]:
        if not GAPS_FILE.exists():
            return []
        lines = GAPS_FILE.read_text(encoding="utf-8").strip().splitlines()
        return [json.loads(line) for line in lines[-limit:]]
