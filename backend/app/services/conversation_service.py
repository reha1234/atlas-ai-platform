from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.repositories.conversation_repository import ConversationRepository
from app.schemas.conversation import ConversationCreate, ConversationResponse


class ConversationService:
    """Business logic for conversations.

    Receives Pydantic schemas as input, returns Pydantic schemas as output.
    Uses ConversationRepository for data access — never queries DB directly.
    """

    def __init__(self, db: Session) -> None:
        self.repo = ConversationRepository(db)

    def create_conversation(
        self, data: ConversationCreate
    ) -> ConversationResponse:
        conversation = Conversation(title=data.title)
        self.repo.create(conversation)
        return ConversationResponse.model_validate(conversation)

    def get_conversation(self, conversation_id: str) -> ConversationResponse | None:
        conversation = self.repo.get_by_id(conversation_id)
        if conversation is None:
            return None
        return ConversationResponse.model_validate(conversation)

    def list_conversations(
        self, skip: int = 0, limit: int = 100
    ) -> list[ConversationResponse]:
        conversations = self.repo.list(skip=skip, limit=limit)
        return [
            ConversationResponse.model_validate(c) for c in conversations
        ]

    def delete_conversation(self, conversation_id: str) -> bool:
        return self.repo.delete(conversation_id)
