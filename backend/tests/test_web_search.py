from app.services.web_search_service import WebSearchService


def test_web_search_returns_list():
    service = WebSearchService(max_results=2)
    results = service.search("Python programming")
    assert isinstance(results, list)
    assert len(results) <= 2


def test_web_search_context_format():
    service = WebSearchService(max_results=2)
    context = service.search_as_context("Python programming")
    if context:
        assert "Source:" in context or "[" in context
