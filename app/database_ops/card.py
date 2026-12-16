import uuid
from collections.abc import Collection, Mapping

from sqlalchemy import delete, func
from sqlalchemy.orm import selectinload
from sqlmodel import Session, col, select

from app.models.card import Card
from app.models.card_field_value import CardFieldValue
from app.models.deck import Deck


def db_stage_create_card_field_values(
    db: Session, card_id: uuid.UUID, values: dict[uuid.UUID, str]
) -> None:
    """One value row per item, added but not flushed: the caller's next flush or commit
    writes them together."""
    for field_def_id, value in values.items():
        db.add(CardFieldValue(card_id=card_id, field_def_id=field_def_id, value=value))


def db_stage_create_card(db: Session, deck_id: uuid.UUID, values: dict[uuid.UUID, str]) -> Card:
    """The card is flushed so its id exists for the value rows, which are added but not
    flushed. The returned card does not have `values` loaded; a caller that needs them
    reads the card back after its own commit."""
    card = Card(deck_id=deck_id)
    db.add(card)
    db.flush()
    db_stage_create_card_field_values(db, card.id, values)
    return card


def db_read_card(db: Session, card_id: uuid.UUID, user_id: uuid.UUID) -> Card | None:
    return db.exec(
        select(Card)
        .join(Deck, Deck.id == Card.deck_id)
        .where(Card.id == card_id, Deck.user_id == user_id)
        .options(selectinload(Card.values))
    ).first()


def db_read_cards(
    db: Session, card_ids: Collection[uuid.UUID], user_id: uuid.UUID
) -> list[Card]:
    """Those of the cards that are the user's, `values` loaded, in no particular order."""
    return list(
        db.exec(
            select(Card)
            .join(Deck, Deck.id == Card.deck_id)
            .where(col(Card.id).in_(card_ids), Deck.user_id == user_id)
            .options(selectinload(Card.values))
        ).all()
    )


def db_read_card_for_deck(db: Session, card_id: uuid.UUID, deck_id: uuid.UUID) -> Card | None:
    """The card only if it belongs to this deck, `values` loaded. No ownership join: the
    caller has already ownership-checked the deck, so the deck match is the whole scope.

    `values` is loaded fresh only when this session has not loaded the card before, since
    an eager load does not overwrite a collection already in the identity map. The batch
    edit relies on that first load coming after its flush of backfilled rows."""
    return db.exec(
        select(Card)
        .where(Card.id == card_id, Card.deck_id == deck_id)
        .options(selectinload(Card.values))
    ).first()


def db_read_card_ids_for_deck(db: Session, deck_id: uuid.UUID) -> list[uuid.UUID]:
    return list(db.exec(select(Card.id).where(Card.deck_id == deck_id)).all())


def db_read_deck_id_by_card(
    db: Session, card_ids: Collection[uuid.UUID]
) -> dict[uuid.UUID, uuid.UUID]:
    """`{card.id: card.deck_id}` for the ids that still exist. Unscoped: the caller has
    already ownership-checked the run these cards came from."""
    return dict(db.exec(select(Card.id, Card.deck_id).where(col(Card.id).in_(card_ids))).all())


def db_read_cards_for_deck(db: Session, deck_id: uuid.UUID, user_id: uuid.UUID) -> list[Card]:
    return list(
        db.exec(
            select(Card)
            .join(Deck, Deck.id == Card.deck_id)
            .where(Card.deck_id == deck_id, Deck.user_id == user_id)
            .order_by(col(Card.last_activity_at).desc(), col(Card.id))
            .options(selectinload(Card.values))
        ).all()
    )


def db_read_cards_with_values_for_deck(db: Session, deck_id: uuid.UUID) -> list[Card]:
    """Deliberately unscoped — see db_read_deck_for_copy; deck_id is already
    established as valid copy source material by the caller."""
    return list(
        db.exec(
            select(Card)
            .where(Card.deck_id == deck_id)
            .options(selectinload(Card.values))
        ).all()
    )


def db_read_cards_with_values(db: Session, card_ids: Collection[uuid.UUID]) -> list[Card]:
    """Unscoped: the caller has already ownership-checked these cards, or the run they came
    from. In no particular order."""
    return list(
        db.exec(
            select(Card).where(col(Card.id).in_(card_ids)).options(selectinload(Card.values))
        ).all()
    )


def db_stage_update_card_values(
    db: Session, card: Card, values: Mapping[uuid.UUID, str]
) -> None:
    """Writes these values of the card and leaves its others, with no flush. `card.values` does
    not show a value the card had no row for until the card is read again after a commit."""
    existing = {v.field_def_id: v for v in card.values}
    for field_def_id, value in values.items():
        if field_def_id in existing:
            existing[field_def_id].value = value
        else:
            db.add(CardFieldValue(card_id=card.id, field_def_id=field_def_id, value=value))


def db_read_owned_card_ids(
    db: Session, user_id: uuid.UUID, ids: Collection[uuid.UUID]
) -> set[uuid.UUID]:
    """The subset of `ids` that exist and belong to user_id (via their deck) —
    compute_deletion_impact's ownership check."""
    if not ids:
        return set()
    return set(
        db.exec(
            select(Card.id)
            .join(Deck, Deck.id == Card.deck_id)
            .where(col(Card.id).in_(ids), Deck.user_id == user_id)
        ).all()
    )


def db_read_card_ids_for_decks(db: Session, deck_ids: Collection[uuid.UUID]) -> set[uuid.UUID]:
    """Every card of these decks, the deletion closure's cards-of-decks set. Plural
    counterpart to db_read_card_ids_for_deck, which single-deck callers keep using."""
    if not deck_ids:
        return set()
    return set(db.exec(select(Card.id).where(col(Card.deck_id).in_(deck_ids))).all())


def db_count_cards_for_decks(
    db: Session, deck_ids: Collection[uuid.UUID], excluding: Collection[uuid.UUID]
) -> int:
    """How many cards on these decks are not already in `excluding` — the deletion
    closure's affected_card_count: cards a field delete shrinks but doesn't remove."""
    if not deck_ids:
        return 0
    query = select(func.count()).select_from(Card).where(col(Card.deck_id).in_(deck_ids))
    if excluding:
        query = query.where(col(Card.id).not_in(excluding))
    return db.exec(query).one()


def db_stage_delete_cards(db: Session, ids: Collection[uuid.UUID]) -> None:
    """Bulk delete by id, no commit — apply_deletion owns the transaction."""
    if not ids:
        return
    db.execute(delete(Card).where(col(Card.id).in_(ids)))
