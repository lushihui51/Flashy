import uuid
from collections import defaultdict
from collections.abc import Mapping, Sequence

from sqlmodel import Session

from app.database_ops.card import (
    db_read_cards,
    db_read_cards_with_values,
    db_stage_update_card_values,
)
from app.database_ops.deck import db_read_decks
from app.database_ops.field_def import db_read_field_defs_for_decks
from app.models.card import Card
from app.refusals import ThingNotFound
from app.services.activity import touch
from app.services.card_values import CardValuesError, is_blank, reject_unknown_fields


def change_cards(
    db: Session, user_id: uuid.UUID, changes: Sequence[tuple[uuid.UUID, Mapping[uuid.UUID, str]]]
) -> list[Card]:
    """Writes each card's values given, leaves its others as they are, and touches each card and
    each card's deck, in one transaction. Returns the cards in the order given, their values
    loaded. Raises ThingNotFound for a card that is not the user's, and CardValuesError for a
    field not of the card's deck, a card that would be left with no value, or, with the text
    `card is named twice` and the `index` of its second place, a card named twice; either way
    nothing is written."""
    cards = {card.id: card for card in db_read_cards(db, [id for id, _ in changes], user_id)}
    decks = db_read_decks(db, {card.deck_id for card in cards.values()}, user_id)
    field_ids_by_deck: dict[uuid.UUID, set[uuid.UUID]] = defaultdict(set)
    for field in db_read_field_defs_for_decks(db, [deck.id for deck in decks]):
        field_ids_by_deck[field.deck_id].add(field.id)

    seen: set[uuid.UUID] = set()
    for index, (card_id, values) in enumerate(changes):
        if card_id in seen:
            raise CardValuesError("card is named twice", index)
        seen.add(card_id)
        card = cards.get(card_id)
        if card is None:
            raise ThingNotFound("Card", card_id)
        field_ids = field_ids_by_deck[card.deck_id]
        reject_unknown_fields(values, field_ids, index)
        merged = {value.field_def_id: value.value for value in card.values} | dict(values)
        if all(is_blank(merged.get(field_id, "")) for field_id in field_ids):
            raise CardValuesError("card has no values", index)

    touch(db, *cards.values(), *decks)
    for card_id, values in changes:
        db_stage_update_card_values(db, cards[card_id], values)
    db.commit()
    changed = {card.id: card for card in db_read_cards_with_values(db, seen)}
    return [changed[card_id] for card_id, _ in changes]
