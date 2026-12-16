import uuid
from enum import Enum

from sqlalchemy import CheckConstraint
from sqlmodel import Column, Field, String, UniqueConstraint

from app.models.base import AppModel, TimestampMixin


class AssistantStep(str, Enum):
    """How far a connected assistant may go. Each step includes every one above it here."""

    read = "read"
    make = "make"
    change = "change"
    delete = "delete"

    def includes(self, needed: "AssistantStep") -> bool:
        """Whether an assistant on this step may use a tool that needs `needed`."""
        steps = list(AssistantStep)
        return steps.index(needed) <= steps.index(self)


class Assistant(AppModel, TimestampMixin, table=True):
    """An AI assistant connected to its user's library. It is connected for as long as its row
    exists."""

    __table_args__ = (
        UniqueConstraint("user_id", "name"),
        UniqueConstraint("user_id", "unnamed_number", name="uq_assistant_user_id_unnamed_number"),
        CheckConstraint("step IN ('read', 'make', 'change', 'delete')", name="step_valid"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="app_user.id", ondelete="CASCADE")
    # The name Clerk records for the assistant's client, or the client's id where the client
    # gave none. A row with `unnamed_number` set is never shown by its `name`.
    name: str
    # A row read from the database holds the step's plain string, not an AssistantStep.
    step: AssistantStep = Field(
        default=AssistantStep.make, sa_column=Column(String, nullable=False)
    )
    # Which of the user's assistants that gave no name this is, from 1; null for one that
    # gave a name.
    unnamed_number: int | None = Field(default=None)
