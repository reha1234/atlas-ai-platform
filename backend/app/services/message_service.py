from sqlalchemy.orm import Session

from app.models.message import Message
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository
from app.schemas.message import MessageCreate, MessageResponse


class MessageService:
    """Business logic for messages.

    Validates that a conversation exists before adding a message.
    Uses MessageRepository for data access.
    """

    def __init__(self, db: Session) -> None:
        self.repo = MessageRepository(db)
        self.conversation_repo = ConversationRepository(db)

    def add_message(
        self, conversation_id: str, data: MessageCreate
    ) -> MessageResponse | None:
        conversation = self.conversation_repo.get_by_id(conversation_id)
        if conversation is None:
            return None

        message = Message(
            conversation_id=conversation_id,
            role=data.role,
            content=data.content,
        )
        self.repo.create(message)
        return MessageResponse.model_validate(message)

    def list_messages(
        self, conversation_id: str
    ) -> list[MessageResponse]:
        messages = self.repo.list_by_conversation(conversation_id)
        return [
            MessageResponse.model_validate(m) for m in messages
        ]
