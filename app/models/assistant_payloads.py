"""What the assistants' server's tools return, as an AI assistant sees it. These shapes hold no
readiness, mastery, practice or run."""

import uuid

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
