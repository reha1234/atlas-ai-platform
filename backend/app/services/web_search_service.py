from duckduckgo_search import DDGS


class WebSearchService:
    """Search the web using DuckDuckGo (no API key required).

    Used as a fallback when internal knowledge base
    doesn't have enough information to answer a query.
    """

    def __init__(self, max_results: int = 5) -> None:
        self.max_results = max_results

    def search(self, query: str) -> list[dict]:
        """Search the web and return results.

        Returns list of dicts with keys: title, body, href
        """
        results: list[dict] = []
        try:
            with DDGS() as ddgs:
                for r in ddgs.text(
                    query,
                    max_results=self.max_results,
                ):
                    results.append(
                        {
                            "title": r.get("title", ""),
                            "body": r.get("body", ""),
                            "href": r.get("href", ""),
                        }
                    )
        except Exception:
            return []

        return results

    def search_as_context(self, query: str) -> str:
        """Search and format results as context string for LLM prompt."""
        results = self.search(query)
        if not results:
            return ""

        parts = []
        for i, r in enumerate(results, 1):
            parts.append(
                f"[{i}] {r['title']}\n{r['body']}\nSource: {r['href']}"
            )

        return "\n\n".join(parts)
