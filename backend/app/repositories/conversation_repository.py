from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[Conversation]):
    """Repository for Conversation-specific data access.

    Inherits generic CRUD from BaseRepository.
    Add any conversation-specific queries here (e.g. search by title).
    """

    model = Conversation

    def delete(self, conversation_id: str) -> bool:
        conversation = self.get_by_id(conversation_id)
        if conversation is None:
            return False

        # Delete related messages first
        self.db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).delete(synchronize_session=False)

        # Then delete the conversation
        self.db.delete(conversation)
        self.db.commit()
        return True
