from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.conversation import ConversationCreate, ConversationResponse
from app.services.conversation_service import ConversationService

router = APIRouter(prefix="/conversations", tags=["Conversations"])


@router.post(
    "/",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new conversation",
)
def create_conversation(
    data: ConversationCreate,
    db: Session = Depends(get_db),
) -> ConversationResponse:
    service = ConversationService(db)
    return service.create_conversation(data)


@router.get(
    "/",
    response_model=list[ConversationResponse],
    summary="List all conversations",
)
def list_conversations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> list[ConversationResponse]:
    service = ConversationService(db)
    return service.list_conversations(skip=skip, limit=limit)


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
    summary="Get a conversation by ID",
)
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
) -> ConversationResponse:
    service = ConversationService(db)
    conversation = service.get_conversation(conversation_id)
    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    return conversation


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a conversation",
)
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
) -> None:
    service = ConversationService(db)
    deleted = service.delete_conversation(conversation_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
