import json

from app.services.gap_logger import GapLogger
from app.services.intent_service import QueryIntent


def test_gap_logger_writes_and_reads(tmp_path, monkeypatch):
    gap_file = tmp_path / "gaps.jsonl"
    monkeypatch.setattr("app.services.gap_logger.GAPS_FILE", gap_file)

    GapLogger.log(
        question="test question",
        intent=QueryIntent.KNOWLEDGE,
        rag_confidence=0.1,
        sources_tried=["knowledge_base(miss)"],
    )

    assert gap_file.exists()
    entry = json.loads(gap_file.read_text(encoding="utf-8").strip())
    assert entry["question"] == "test question"
    assert entry["intent"] == "knowledge_base"

    recent = GapLogger.read_recent()
    assert len(recent) == 1
