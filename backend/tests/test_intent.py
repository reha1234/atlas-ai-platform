from app.services.intent_service import (
    QueryIntent,
    classify_intent,
    expand_query,
    is_sales_query,
)


def test_classify_knowledge_intent():
    assert classify_intent("Bagaimana prosedur pengajuan cuti?") == QueryIntent.KNOWLEDGE
    assert classify_intent("What is the leave policy?") == QueryIntent.KNOWLEDGE


def test_classify_database_intent():
    assert classify_intent("Berapa total penjualan Q1 2026?") == QueryIntent.DATABASE
    assert classify_intent("How many employees in Engineering?") == QueryIntent.DATABASE


def test_classify_web_search_intent():
    assert classify_intent("Berita AI terbaru hari ini") == QueryIntent.WEB_SEARCH
    assert classify_intent("Latest news about technology") == QueryIntent.WEB_SEARCH


def test_expand_query_cuti():
    expanded = expand_query("prosedur cuti")
    assert len(expanded) >= 2
    assert any("leave" in q.lower() for q in expanded)


def test_is_sales_query():
    assert is_sales_query("total penjualan Q1 2026")
    assert not is_sales_query("prosedur cuti")


def test_should_query_postgresql_typos():
    from app.services.intent_service import should_query_postgresql

    assert should_query_postgresql("dapartement engineering")
    assert should_query_postgresql("Berapa total penjualan Q1 2026?")
    assert should_query_postgresql("berapa karyawan di departemen HR?")
