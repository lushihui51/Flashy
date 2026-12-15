"""connected_assistants

Revision ID: ac82bf471681
Revises: e91cd2d84924
Create Date: 2026-12-15 18:09:33.351840

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'ac82bf471681'
down_revision: Union[str, Sequence[str], None] = 'e91cd2d84924'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('assistant',
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('user_id', sa.Uuid(), nullable=False),
    sa.Column('name', sa.String(), nullable=False),
    sa.Column('step', sa.String(), nullable=False),
    sa.Column('unnamed_number', sa.Integer(), nullable=True),
    sa.CheckConstraint("step IN ('read', 'make', 'change', 'delete')", name='ck_assistant_step_valid'),
    sa.ForeignKeyConstraint(['user_id'], ['app_user.id'], name='fk_assistant_user_id_app_user', ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name='pk_assistant'),
    sa.UniqueConstraint('user_id', 'name', name='uq_assistant_user_id'),
    sa.UniqueConstraint('user_id', 'unnamed_number', name='uq_assistant_user_id_unnamed_number')
    )
    op.create_table('assistant_token',
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('user_id', sa.Uuid(), nullable=False),
    sa.Column('client_id', sa.String(), nullable=False),
    sa.Column('token', sa.String(), nullable=False),
    sa.Column('assistant_id', sa.Uuid(), nullable=True),
    sa.ForeignKeyConstraint(['assistant_id'], ['assistant.id'], name='fk_assistant_token_assistant_id_assistant', ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['user_id'], ['app_user.id'], name='fk_assistant_token_user_id_app_user', ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name='pk_assistant_token'),
    sa.UniqueConstraint('token', name='uq_assistant_token_token')
    )
    op.create_index('ix_assistant_token_user_id', 'assistant_token', ['user_id', 'client_id'], unique=False)
    op.add_column('app_user', sa.Column('last_unnamed_assistant_number', sa.Integer(), server_default='0', nullable=False))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('app_user', 'last_unnamed_assistant_number')
    op.drop_index('ix_assistant_token_user_id', table_name='assistant_token')
    op.drop_table('assistant_token')
    op.drop_table('assistant')
