from app.models.conversation import Conversation
from app.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[Conversation]):
    """Repository for Conversation-specific data access.

    Inherits generic CRUD from BaseRepository.
    Add any conversation-specific queries here (e.g. search by title).
    """

    model = Conversation
