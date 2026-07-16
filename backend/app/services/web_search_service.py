import logging

logger = logging.getLogger(__name__)


class WebSearchService:
    """Search the web using DuckDuckGo (no API key required)."""

    def __init__(self, max_results: int = 5) -> None:
        self.max_results = max_results

    def _get_ddgs(self):
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS
        return DDGS

    def search(self, query: str) -> list[dict]:
        results: list[dict] = []
        DDGS = self._get_ddgs()

        try:
            with DDGS() as ddgs:
                raw = ddgs.text(query, max_results=self.max_results)
                for r in raw:
                    results.append(
                        {
                            "title": r.get("title", ""),
                            "body": r.get("body", ""),
                            "href": r.get("href", r.get("link", "")),
                        }
                    )
        except Exception as exc:
            logger.warning("Web search failed (primary): %s", exc)

        if not results:
            try:
                with DDGS() as ddgs:
                    raw = ddgs.text(
                        f"{query} news",
                        max_results=self.max_results,
                        region="wt-wt",
                    )
                    for r in raw:
                        results.append(
                            {
                                "title": r.get("title", ""),
                                "body": r.get("body", ""),
                                "href": r.get("href", r.get("link", "")),
                            }
                        )
            except Exception as exc:
                logger.warning("Web search failed (fallback): %s", exc)

        logger.info("Web search '%s': %d results", query[:50], len(results))
        return results

    def search_as_context(self, query: str) -> str:
        results = self.search(query)
        if not results:
            return ""

        parts = []
        for i, r in enumerate(results, 1):
            parts.append(
                f"[{i}] {r['title']}\n{r['body']}\nSource: {r['href']}"
            )

        return "\n\n".join(parts)
