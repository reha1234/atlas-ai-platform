import hashlib
import logging
import re

from groq import Groq

from app.core.config import settings
from app.rag.rag_pipeline import RAGPipeline
from app.services.analytics_service import AnalyticsService
from app.services.cache_service import CacheService
from app.services.fallback_service import FallbackService
from app.services.gap_logger import GapLogger
from app.services.intent_service import (
    QueryIntent,
    classify_intent,
    is_hr_analytics_query,
    is_sales_query,
    should_query_postgresql,
)
from app.services.sales_service import SalesService
from app.services.web_search_service import WebSearchService

logger = logging.getLogger(__name__)

_llm_instance: "LLMService | None" = None

RAG_CONFIDENCE_THRESHOLD = 0.35


def get_llm_service() -> "LLMService":
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LLMService()
    return _llm_instance


class LLMService:
    """Multi-step AI orchestrator: KB → PostgreSQL → Web → Helpful fallback."""

    def __init__(self) -> None:
        self._client = Groq(api_key=settings.groq_api_key)
        self._model = settings.groq_model
        self._rag = RAGPipeline()
        self._web_search = WebSearchService(max_results=5)
        self._cache = CacheService(ttl=300)
        self._fallback = FallbackService()

    @staticmethod
    def _system_prompt(*, is_fallback: bool = False, web_external: bool = False) -> str:
        base = (
            "You are Atlas, an Enterprise AI Knowledge & Analytics assistant. "
            "Answer in Indonesian unless the user writes in English. "
            "When knowledge base context is provided, cite the source filename. "
            "When PostgreSQL data is provided, use EXACT numbers. "
            "Format procedures as numbered steps. Be concise and professional."
        )
        if web_external:
            base += (
                " The answer uses EXTERNAL web sources — add a disclaimer that "
                "this may not reflect internal company policy."
            )
        if is_fallback:
            base += (
                " No internal data was found. Do NOT say 'I don't know' plainly. "
                "Acknowledge the gap, provide helpful suggestions, list available "
                "alternatives, and offer to help with related questions. "
                "Use emoji sections: 📋 💡 🔗"
            )
        return base

    def _get_hr_analytics_context(self, query: str) -> str:
        service = AnalyticsService()

        # Match "di departemen Engineering" or "dapartement engineering"
        dept_match = re.search(
            r"(?:in|di|dari|department|departemen|departement|dapartement|dept)\s+(\w+)",
            query,
            re.IGNORECASE,
        )
        dept_from_name = re.search(
            r"\b(engineering|marketing|sales|hr|finance)\b",
            query,
            re.IGNORECASE,
        )

        dept_name: str | None = None
        if dept_match:
            dept_name = dept_match.group(1).capitalize()
        elif dept_from_name and is_hr_analytics_query(query):
            dept_name = dept_from_name.group(1).capitalize()

        if dept_name:
            if dept_name.lower() == "hr":
                dept_name = "HR"
            employees = service.get_employees_by_department(dept_name)
            if employees:
                lines = [
                    f"Employees in {dept_name} department:",
                    *[
                        f"- {e['name']} ({e['position']}), salary: ${e['salary']:,.2f}"
                        for e in employees
                    ],
                ]
                return "\n".join(lines)

        summary = service.get_summary()
        lines = [
            "Company Analytics Summary (PostgreSQL):",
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

    def _get_database_context(self, query: str) -> str:
        if is_sales_query(query):
            try:
                ctx = SalesService().query_context(query)
                if ctx:
                    return ctx
            except Exception as exc:
                logger.error("Sales query failed: %s", exc, exc_info=True)

        if is_hr_analytics_query(query):
            try:
                return self._get_hr_analytics_context(query)
            except Exception as exc:
                logger.error("HR analytics query failed: %s", exc, exc_info=True)

        return ""

    def _search_knowledge(self, query: str, intent: QueryIntent) -> tuple[str, float]:
        if intent not in (QueryIntent.KNOWLEDGE, QueryIntent.GENERAL):
            return "", 0.0

        context, confidence = self._rag.get_context_with_confidence(
            query, min_score=RAG_CONFIDENCE_THRESHOLD
        )
        if context:
            return context, confidence

        if intent == QueryIntent.KNOWLEDGE:
            context, confidence = self._rag.get_context_with_confidence(
                f"leave policy cuti pengajuan {query}",
                min_score=RAG_CONFIDENCE_THRESHOLD,
            )
        return context, confidence

    def _call_llm(
        self,
        prompt: str,
        *,
        is_fallback: bool = False,
        web_external: bool = False,
    ) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": self._system_prompt(
                    is_fallback=is_fallback, web_external=web_external
                )},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1024,
        )
        return response.choices[0].message.content

    def _cache_key(self, query: str) -> str:
        digest = hashlib.sha256(query.strip().lower().encode()).hexdigest()[:16]
        return f"chat:v2:response:{digest}"

    def generate_response(self, query: str) -> str:
        cache_key = self._cache_key(query)
        cached = self._cache.get(cache_key)
        if cached:
            logger.info("Cache hit for query: %s", query[:50])
            return cached["response"]

        intent = classify_intent(query)
        sources_tried: list[str] = []

        # Step 1: Knowledge base
        context, rag_confidence = self._search_knowledge(query, intent)
        if context:
            sources_tried.append("knowledge_base")
        else:
            sources_tried.append("knowledge_base(miss)")

        # Step 2: PostgreSQL — always try when query looks analytics/sales related
        analytics_context = ""
        if intent in (QueryIntent.DATABASE, QueryIntent.GENERAL) or should_query_postgresql(query):
            analytics_context = self._get_database_context(query)
            sources_tried.append(
                "postgresql" if analytics_context else "postgresql(miss)"
            )

        # PostgreSQL data beats RAG for analytics/sales questions
        if analytics_context and should_query_postgresql(query):
            context = ""

        has_internal = bool(context or analytics_context)

        # Step 3: Web search fallback
        web_context = ""
        web_external = False
        if intent == QueryIntent.WEB_SEARCH:
            web_context = self._web_search.search_as_context(query)
            web_external = bool(web_context)
            sources_tried.append("web_search" if web_context else "web_search(miss)")
        elif not has_internal:
            web_context = self._web_search.search_as_context(query)
            web_external = bool(web_context)
            sources_tried.append(
                "web_search(fallback)" if web_context else "web_search(miss)"
            )

        logger.info(
            "Pipeline intent=%s rag=%.2f internal=%s web=%s tried=%s",
            intent.value,
            rag_confidence,
            has_internal,
            bool(web_context),
            sources_tried,
        )

        # Step 4a: Answer with internal + optional web context
        if has_internal or (web_context and intent == QueryIntent.WEB_SEARCH):
            prompt_parts = []
            if analytics_context:
                prompt_parts.append(
                    "Data from PostgreSQL (PRIORITY — use these exact numbers):\n\n"
                    + analytics_context
                )
            if context:
                prompt_parts.append(f"Context from knowledge base:\n\n{context}")
            if web_context:
                label = "Web search results (external source)"
                if web_external and not has_internal:
                    label += " — include disclaimer about external info"
                prompt_parts.append(f"{label}:\n\n{web_context}")

            combined = "\n\n---\n\n".join(prompt_parts)
            prompt = (
                f"{combined}\n\n"
                f"---\n\nQuestion: {query}\n\n"
                f"Answer based on the context above. Cite sources:"
            )
            answer = self._call_llm(prompt, web_external=web_external and not has_internal)

        # Step 4b: Web-only fallback with disclaimer
        elif web_context:
            answer = self._call_llm(
                f"{self._fallback.build_web_fallback_context(web_context)}\n\n"
                f"Question: {query}\n\n"
                f"Summarize the web results helpfully in Indonesian:",
                web_external=True,
            )

        # Step 4c: Ultimate helpful fallback
        else:
            GapLogger.log(
                question=query,
                intent=intent,
                rag_confidence=rag_confidence,
                had_db_data=False,
                had_web_data=False,
                sources_tried=sources_tried,
            )
            available_sales = self._fallback.list_available_sales()
            fallback_prompt = self._fallback.build_llm_fallback_instructions(
                query, intent, available_sales
            )
            try:
                answer = self._call_llm(fallback_prompt, is_fallback=True)
            except Exception as exc:
                logger.warning("LLM fallback failed, using template: %s", exc)
                answer = self._fallback.build_helpful_response(query, intent)

        self._cache.set(cache_key, {"response": answer})
        return answer
