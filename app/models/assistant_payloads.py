"""What the assistants' server's tools take and return, as an AI assistant sees it, holding no
readiness, mastery, practice or run; and a user's connected assistants, as the user sees and sets
them."""

import uuid
from datetime import date

from app.models.assistant import AssistantStep
from app.models.base import AppModel
from app.models.field_def import FieldType


class DeckListed(AppModel):
    id: uuid.UUID
    name: str
    card_count: int
    # In the deck's own order.
    field_names: list[str]


class FieldShown(AppModel):
    id: uuid.UUID
    name: str
    type: FieldType


class CardShown(AppModel):
    id: uuid.UUID
    # A value for every field of the deck, by the field's id; "" where the card has none.
    values: dict[uuid.UUID, str]


class DeckShown(AppModel):
    id: uuid.UUID
    name: str
    # In the deck's own order.
    fields: list[FieldShown]


class DeckWhole(DeckShown):
    cards: list[CardShown]


class FieldRename(AppModel):
    id: uuid.UUID
    # The new name.
    name: str


class CardChange(AppModel):
    id: uuid.UUID
    # The new values alone, by the field's id; "" empties one.
    values: dict[uuid.UUID, str]


class AssistantRead(AppModel):
    """A connected assistant as Settings lists it. Exactly one of `name` and `unnamed_number`
    is set: an assistant that gave no name has its number and never what Clerk records for it."""

    id: uuid.UUID
    name: str | None
    unnamed_number: int | None
    step: AssistantStep
    # In the user's stored zone.
    connected_day: date


class AssistantsRead(AppModel):
    # The whole address a user gives an AI assistant to connect it.
    assistants_url: str
    # Most recently connected first.
    assistants: list[AssistantRead]


class AssistantUpdate(AppModel):
    step: AssistantStep
