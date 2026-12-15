import uuid

from sqlalchemy import Index
from sqlmodel import Field

from app.models.base import AppModel, TimestampMixin


class AssistantToken(AppModel, TimestampMixin, table=True):
    """A proof kept from a connected AI assistant: an access token Clerk issued under its user's
    approval, with which Clerk can be asked to end that approval."""

    __table_args__ = (Index(None, "user_id", "client_id"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="app_user.id", ondelete="CASCADE")
    # The id Clerk gives the assistant's client, which several approvals can share.
    client_id: str
    token: str = Field(unique=True)
    # Null once the assistant is disconnected, until Clerk confirms the approval ended.
    assistant_id: uuid.UUID | None = Field(
        default=None, foreign_key="assistant.id", ondelete="SET NULL"
    )
