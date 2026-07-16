from app.schemas.conversation import ConversationCreate, ConversationResponse
from app.schemas.message import MessageCreate, MessageResponse, ChatRequest


def test_conversation_create_valid():
    data = ConversationCreate(title="Test Conversation")
    assert data.title == "Test Conversation"


def test_conversation_create_empty_title():
    try:
        ConversationCreate(title="")
        assert False, "Should fail validation"
    except Exception:
        pass


def test_message_create_valid():
    data = MessageCreate(role="user", content="Hello")
    assert data.role == "user"
    assert data.content == "Hello"


def test_chat_request_valid():
    data = ChatRequest(query="What is RAG?")
    assert data.query == "What is RAG?"


def test_chat_request_empty():
    try:
        ChatRequest(query="")
        assert False, "Should fail validation"
    except Exception:
        pass
