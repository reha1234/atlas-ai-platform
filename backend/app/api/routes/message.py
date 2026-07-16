from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.message import Message
from app.schemas.message import ChatRequest, MessageCreate, MessageResponse
from app.services.message_service import MessageService

router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["Messages"],
)


@router.post(
    "/",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a message to a conversation",
)
def add_message(
    conversation_id: str,
    data: MessageCreate,
    db: Session = Depends(get_db),
) -> MessageResponse:
    service = MessageService(db)
    message = service.add_message(conversation_id, data)
    if message is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    return message


@router.get(
    "/",
    response_model=list[MessageResponse],
    summary="List all messages in a conversation",
)
def list_messages(
    conversation_id: str,
    db: Session = Depends(get_db),
) -> list[MessageResponse]:
    service = MessageService(db)
    return service.list_messages(conversation_id)


chat_router = APIRouter(
    prefix="/conversations/{conversation_id}/chat",
    tags=["Chat"],
)


@chat_router.post(
    "/",
    response_model=list[MessageResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Send a query and get an AI-powered response with RAG context",
)
def chat(
    conversation_id: str,
    data: ChatRequest,
    db: Session = Depends(get_db),
) -> list[MessageResponse]:
    from app.services.llm_service import get_llm_service

    service = MessageService(db)
    conv = service.conversation_repo.get_by_id(conversation_id)
    if conv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    user_msg = Message(
        conversation_id=conversation_id,
        role="user",
        content=data.query,
    )
    service.repo.create(user_msg)

    try:
        llm = get_llm_service()
        answer = llm.generate_response(data.query)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"LLM service error: {str(e)}",
        )

    assistant_msg = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=answer,
    )
    service.repo.create(assistant_msg)

    return [
        MessageResponse.model_validate(user_msg),
        MessageResponse.model_validate(assistant_msg),
    ]
