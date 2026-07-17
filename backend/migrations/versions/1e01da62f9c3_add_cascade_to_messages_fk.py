"""add_cascade_to_messages_fk

Revision ID: 1e01da62f9c3
Revises: 37a25f5ba71c
Create Date: 2026-07-16 19:03:26.015211

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1e01da62f9c3'
down_revision: Union[str, Sequence[str], None] = '37a25f5ba71c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Drop existing foreign key constraint
    op.drop_constraint('messages_conversation_id_fkey', 'messages', type_='foreignkey')
    # Recreate with ON DELETE CASCADE
    op.create_foreign_key(
        'messages_conversation_id_fkey',
        'messages',
        'conversations',
        ['conversation_id'],
        ['id'],
        ondelete='CASCADE'
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Drop CASCADE constraint
    op.drop_constraint('messages_conversation_id_fkey', 'messages', type_='foreignkey')
    # Recreate without CASCADE
    op.create_foreign_key(
        'messages_conversation_id_fkey',
        'messages',
        'conversations',
        ['conversation_id'],
        ['id']
    )
