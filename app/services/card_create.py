import uuid
from collections.abc import Mapping, Sequence

from sqlmodel import Session

from app.database_ops.card import db_read_cards_with_values, db_stage_create_card
from app.database_ops.deck import db_read_deck
from app.database_ops.field_def import db_read_field_defs
from app.models.card import Card
from app.refusals import ThingNotFound
from app.services.activity import touch
from app.services.card_values import CardValuesError, is_blank, reject_unknown_fields


def create_cards(
    db: Session, user_id: uuid.UUID, deck_id: uuid.UUID, cards: Sequence[Mapping[uuid.UUID, str]]
) -> list[Card]:
    """Makes one card of the user's deck for each item, in one transaction, a `""` value for
    every field an item leaves out, and touches the deck. Returns the cards in the order given,
    their values loaded; no item makes nothing and touches nothing. Raises ThingNotFound when the
    deck is not the user's, and CardValuesError for an unknown field or a card with no value;
    either way nothing is written."""
    deck = db_read_deck(db, deck_id, user_id)
    if deck is None:
        raise ThingNotFound("Deck", deck_id)
    if not cards:
        return []

    field_ids = {field.id for field in db_read_field_defs(db, deck_id, user_id)}
    dense_cards = []
    for index, values in enumerate(cards):
        reject_unknown_fields(values, field_ids, index)
        dense_values = {field_id: values.get(field_id, "") for field_id in field_ids}
        if all(is_blank(value) for value in dense_values.values()):
            raise CardValuesError("card has no values", index)
        dense_cards.append(dense_values)

    touch(db, deck)
    card_ids = [db_stage_create_card(db, deck_id, values).id for values in dense_cards]
    db.commit()
    created = {card.id: card for card in db_read_cards_with_values(db, card_ids)}
    return [created[card_id] for card_id in card_ids]
