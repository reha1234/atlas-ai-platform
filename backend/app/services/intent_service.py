import re
from enum import Enum


class QueryIntent(str, Enum):
    KNOWLEDGE = "knowledge_base"
    DATABASE = "database_query"
    WEB_SEARCH = "web_search"
    GENERAL = "general"


KNOWLEDGE_KEYWORDS = re.compile(
    r"\b(cuti|leave|sop|prosedur|procedure|kebijakan|policy|handbook|"
    r"panduan|guideline|onboarding|benefit|insurance|security|keamanan|"
    r"hr|human\s*resource|annual\s*leave|sick\s*leave|maternity|paternity)\b",
    re.IGNORECASE,
)

DATABASE_KEYWORDS = re.compile(
    r"\b(penjualan|sales|revenue|omzet|total|q1|q2|q3|q4|quarter|"
    r"employee|employees|department|departments|departemen|departement|dapartement|"
    r"budget|salary|salaries|"
    r"headcount|karyawan|gaji|anggaran|staff|workforce|"
    r"analytics|data|database|postgresql|laporan|report)\b",
    re.IGNORECASE,
)

WEB_SEARCH_KEYWORDS = re.compile(
    r"\b(berita|news|terbaru|latest|eksternal|external|internet|web|"
    r"cuaca|weather|harga|stock|saham|search|cari\s+di\s+web|"
    r"google|informasi\s+luar)\b",
    re.IGNORECASE,
)

SALES_KEYWORDS = re.compile(
    r"\b(penjualan|sales|revenue|omzet|omset|q1|q2|q3|q4|quarter)\b",
    re.IGNORECASE,
)

KNOWN_DEPARTMENTS = re.compile(
    r"\b(engineering|marketing|sales|hr|finance|human\s*resources)\b",
    re.IGNORECASE,
)

# Indonesian → English expansion for better RAG retrieval (English embeddings)
QUERY_EXPANSIONS: dict[str, str] = {
    "cuti": "leave policy annual leave sick leave pengajuan cuti approval",
    "pengajuan": "submit request approval procedure pengajuan",
    "prosedur": "procedure SOP standard operating process",
    "kebijakan": "policy handbook guideline kebijakan perusahaan",
    "penjualan": "sales revenue total amount quarter",
    "karyawan": "employee staff headcount department",
    "departemen": "department team division",
    "gaji": "salary compensation pay",
    "anggaran": "budget allocation finance",
    "keamanan": "security access control password",
}


def classify_intent(question: str) -> QueryIntent:
    """Classify user question into knowledge, database, web search, or general."""
    if WEB_SEARCH_KEYWORDS.search(question):
        return QueryIntent.WEB_SEARCH
    if KNOWLEDGE_KEYWORDS.search(question) and not SALES_KEYWORDS.search(question):
        return QueryIntent.KNOWLEDGE
    if DATABASE_KEYWORDS.search(question):
        return QueryIntent.DATABASE
    return QueryIntent.GENERAL


def expand_query(query: str) -> list[str]:
    """Expand query with bilingual synonyms for better vector search."""
    queries = [query]
    extra_terms: list[str] = []
    lower = query.lower()

    for term, expansion in QUERY_EXPANSIONS.items():
        if term in lower:
            extra_terms.append(expansion)

    if extra_terms:
        queries.append(f"{query} {' '.join(extra_terms)}")

    return queries


def is_sales_query(query: str) -> bool:
    return bool(SALES_KEYWORDS.search(query))


def is_hr_analytics_query(query: str) -> bool:
    if re.search(
        r"\b(employee|employees|department|departments|budget|salary|"
        r"headcount|karyawan|departemen|departement|dapartement|dept|"
        r"gaji|anggaran|staff|perusahaan)\b",
        query,
        re.IGNORECASE,
    ):
        return True
    # "engineering department" or "dapartement engineering" — dept name + dept word
    if KNOWN_DEPARTMENTS.search(query) and re.search(
        r"\b(departemen|department|departement|dapartement|dept|karyawan|"
        r"employee|staff|budget|gaji|anggaran|berapa|how\s*many)\b",
        query,
        re.IGNORECASE,
    ):
        return True
    return False


def should_query_postgresql(query: str) -> bool:
    """True when chat should fetch PostgreSQL analytics/sales data."""
    return (
        is_sales_query(query)
        or is_hr_analytics_query(query)
        or bool(DATABASE_KEYWORDS.search(query))
    )
