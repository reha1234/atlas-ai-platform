from app.models.message import Message
from app.repositories.base import BaseRepository


class MessageRepository(BaseRepository[Message]):
    """Repository for Message-specific data access.

    Inherits generic CRUD from BaseRepository.
    Adds queries specific to messages, such as listing
    all messages within a conversation.
    """

    model = Message

    def list_by_conversation(
        self, conversation_id: str
    ) -> list[Message]:
        return (
            self.db.query(self.model)
            .filter(self.model.conversation_id == conversation_id)
            .order_by(self.model.created_at.asc())
            .all()
        )
