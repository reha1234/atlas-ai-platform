from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "application" in data


def test_create_conversation():
    response = client.post(
        "/conversations/",
        json={"title": "Integration Test Conversation"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Integration Test Conversation"
    assert "id" in data


def test_list_conversations():
    client.post("/conversations/", json={"title": "List Test"})
    response = client.get("/conversations/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_conversation_not_found():
    response = client.get("/conversations/nonexistent-id-12345")
    assert response.status_code == 404


def test_delete_conversation():
    create_res = client.post("/conversations/", json={"title": "To Delete"})
    conv_id = create_res.json()["id"]
    response = client.delete(f"/conversations/{conv_id}")
    assert response.status_code == 204


def test_add_message():
    create_res = client.post("/conversations/", json={"title": "Message Test"})
    conv_id = create_res.json()["id"]
    response = client.post(
        f"/conversations/{conv_id}/messages/",
        json={"role": "user", "content": "Hello Atlas"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Hello Atlas"
    assert data["role"] == "user"


def test_list_messages():
    create_res = client.post("/conversations/", json={"title": "List Messages"})
    conv_id = create_res.json()["id"]
    client.post(
        f"/conversations/{conv_id}/messages/",
        json={"role": "user", "content": "Test message"},
    )
    response = client.get(f"/conversations/{conv_id}/messages/")
    assert response.status_code == 200
    assert len(response.json()) >= 1


@patch("app.services.llm_service.Groq")
def test_chat_endpoint(mock_groq_class):
    mock_client = MagicMock()
    mock_groq_class.return_value = mock_client
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="Hello! I am Atlas."))]
    )

    create_res = client.post("/conversations/", json={"title": "Chat Test"})
    conv_id = create_res.json()["id"]

    with patch("app.api.routes.message.get_llm_service") as mock_get_llm:
        from app.services.llm_service import LLMService

        mock_llm = MagicMock(spec=LLMService)
        mock_llm.generate_response.return_value = "Hello! I am Atlas."
        mock_get_llm.return_value = mock_llm

        response = client.post(
            f"/conversations/{conv_id}/chat/",
            json={"query": "Hello"},
        )

    assert response.status_code == 201
    messages = response.json()
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"


def test_search_endpoint():
    response = client.post("/search/", json={"query": "Python programming"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_knowledge_ingest_endpoint():
    response = client.post("/knowledge/ingest", json={"directory": "knowledge_base"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "queued"
    assert "task_id" in data


@patch("app.api.routes.knowledge.RAGPipeline")
def test_knowledge_search_endpoint(mock_pipeline_class):
    mock_pipeline = MagicMock()
    mock_pipeline_class.return_value = mock_pipeline
    mock_result = MagicMock()
    mock_result.content = "Atlas is an Enterprise AI platform."
    mock_result.source = "atlas_overview.md"
    mock_result.score = 0.15
    mock_pipeline.retrieve.return_value = [mock_result]

    response = client.post("/knowledge/search", json={"query": "Atlas platform"})
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "Atlas platform"
    assert len(data["results"]) == 1
    assert data["results"][0]["source"] == "atlas_overview.md"


def test_analytics_summary():
    response = client.get("/analytics/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_employees" in data
    assert "total_departments" in data
    assert "departments" in data
    assert isinstance(data["departments"], list)


def test_analytics_department_employees():
    response = client.get("/analytics/departments/Engineering/employees")
    assert response.status_code == 200
    employees = response.json()
    assert isinstance(employees, list)
    if employees:
        assert "name" in employees[0]
        assert "salary" in employees[0]


def test_sales_quarter_endpoint():
    response = client.get("/analytics/sales/Q1/2026")
    assert response.status_code == 200
    data = response.json()
    assert data["quarter"] == "Q1"
    assert data["year"] == 2026
    assert data["total_amount"] > 0
    assert len(data["regions"]) >= 1
