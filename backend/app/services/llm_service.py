import hashlib
import logging
import re

from groq import Groq

from app.core.config import settings
from app.rag.rag_pipeline import RAGPipeline
from app.services.analytics_service import AnalyticsService
from app.services.cache_service import CacheService
from app.services.web_search_service import WebSearchService

logger = logging.getLogger(__name__)

_llm_instance: "LLMService | None" = None

ANALYTICS_KEYWORDS = re.compile(
    r"\b(employee|employees|department|departments|budget|salary|salaries|"
    r"headcount|karyawan|departemen|gaji|anggaran|staff|workforce|hiring)\b",
    re.IGNORECASE,
)


def get_llm_service() -> "LLMService":
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LLMService()
    return _llm_instance


class LLMService:
    """Generate responses using Groq with RAG, PostgreSQL analytics, and web search."""

    def __init__(self) -> None:
        self._client = Groq(api_key=settings.groq_api_key)
        self._model = settings.groq_model
        self._rag = RAGPipeline()
        self._web_search = WebSearchService(max_results=5)
        self._cache = CacheService(ttl=300)

    @staticmethod
    def _system_prompt() -> str:
        return (
            "You are Atlas, an Enterprise AI Knowledge & Analytics assistant. "
            "Answer questions based on the provided context from the knowledge base, "
            "company analytics data, or web search results. "
            "When analytics data is provided, use exact numbers from that data. "
            "If no context is available, say you don't know and suggest the user "
            "check the knowledge base or try a web search. "
            "Be concise, accurate, and professional."
        )

    def _is_analytics_query(self, query: str) -> bool:
        return bool(ANALYTICS_KEYWORDS.search(query))

    def _get_analytics_context(self, query: str) -> str:
        service = AnalyticsService()
        summary = service.get_summary()

        dept_match = re.search(
            r"(?:in|dari|department|departemen)\s+(\w+)",
            query,
            re.IGNORECASE,
        )
        if dept_match:
            dept_name = dept_match.group(1).capitalize()
            employees = service.get_employees_by_department(dept_name)
            if employees:
                lines = [
                    f"Employees in {dept_name} department:",
                    *[f"- {e['name']} ({e['position']}), salary: ${e['salary']:,.2f}" for e in employees],
                ]
                return "\n".join(lines)

        lines = [
            "Company Analytics Summary:",
            f"- Total employees: {summary.total_employees}",
            f"- Total departments: {summary.total_departments}",
            f"- Total budget: ${summary.total_budget:,.2f}",
            f"- Average salary: ${summary.avg_salary:,.2f}",
            "",
            "Department breakdown:",
        ]
        for dept in summary.departments:
            lines.append(
                f"- {dept.name}: {dept.headcount} employees, "
                f"budget ${dept.budget:,.2f}, avg salary ${dept.avg_salary:,.2f}"
            )
        return "\n".join(lines)

    def _cache_key(self, query: str) -> str:
        digest = hashlib.sha256(query.strip().lower().encode()).hexdigest()[:16]
        return f"chat:response:{digest}"

    def generate_response(self, query: str) -> str:
        cache_key = self._cache_key(query)
        cached = self._cache.get(cache_key)
        if cached:
            logger.info("Cache hit for query: %s", query[:50])
            return cached["response"]

        context = self._rag.get_context(query, n_results=5)
        analytics_context = ""
        web_context = ""

        if self._is_analytics_query(query):
            try:
                analytics_context = self._get_analytics_context(query)
            except Exception as exc:
                logger.warning("Analytics context failed: %s", exc)

        if not context and not analytics_context:
            web_context = self._web_search.search_as_context(query)

        prompt_parts = []
        if context:
            prompt_parts.append(f"Context from knowledge base:\n\n{context}")
        if analytics_context:
            prompt_parts.append(f"Company analytics data:\n\n{analytics_context}")
        if web_context:
            prompt_parts.append(f"Web search results:\n\n{web_context}")

        if prompt_parts:
            combined = "\n\n---\n\n".join(prompt_parts)
            prompt = (
                f"{combined}\n\n"
                f"---\n\n"
                f"Question: {query}\n\n"
                f"Answer based on the context above:"
            )
        else:
            prompt = (
                f"Question: {query}\n\n"
                f"No relevant context was found in the knowledge base, "
                f"analytics database, or web search. "
                f"Answer based on your general knowledge:"
            )

        logger.info(
            "RAG: %s | Analytics: %s | Web: %s",
            bool(context),
            bool(analytics_context),
            bool(web_context),
        )

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": self._system_prompt()},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=1024,
        )
        answer = response.choices[0].message.content

        self._cache.set(cache_key, {"response": answer})
        return answer
