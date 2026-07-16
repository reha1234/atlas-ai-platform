from unittest.mock import MagicMock, patch

from app.services.fallback_service import FallbackService
from app.services.intent_service import QueryIntent


def test_knowledge_fallback_has_suggestions():
    fb = FallbackService()
    response = fb.build_knowledge_fallback("prosedur cuti khusus")
    assert "HR" in response
    assert "hr_handbook" in response
    assert "Apakah saya bisa bantu" in response


def test_analytics_fallback_lists_available_data():
    fb = FallbackService()
    with patch.object(fb, "list_available_sales") as mock_sales:
        mock_sales.return_value = [
            {"quarter": "Q1", "year": 2026, "total_amount": 68300000000},
        ]
        response = fb.build_analytics_fallback("penjualan Q5 2099")
        assert "Q1 2026" in response
        assert "Rp" in response


def test_web_fallback_has_disclaimer():
    fb = FallbackService()
    response = fb.build_web_fallback_context("Some web result about AI")
    assert "sumber eksternal" in response
    assert "Some web result" in response


def test_general_fallback():
    fb = FallbackService()
    response = fb.build_general_fallback("random question")
    assert "Maaf" in response
    assert "bantu" in response.lower()


def test_build_helpful_response_routes_by_intent():
    fb = FallbackService()
    knowledge = fb.build_helpful_response("cuti", QueryIntent.KNOWLEDGE)
    assert "knowledge base" in knowledge.lower() or "HR" in knowledge

    analytics = fb.build_helpful_response("penjualan", QueryIntent.DATABASE)
    assert "penjualan" in analytics.lower() or "data" in analytics.lower()
