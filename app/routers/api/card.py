import uuid

from fastapi import APIRouter, HTTPException

from app.database import SessionDep
from app.database_ops.card import (
    db_read_card,
    db_read_cards_for_deck,
    db_update_card_values,
)
from app.database_ops.deck import db_read_deck
from app.database_ops.field_def import db_read_field_defs
from app.dependencies import CurrentUserDep, ViewerDep
from app.mastery.config import get_mastery_strategy
from app.models.card import CardCreate, CardRead, CardUpdate
from app.refusals import ThingNotFound
from app.services.activity import touch
from app.services.card_create import create_cards
from app.services.card_values import CardValuesError, is_blank, reject_unknown_fields
from app.services.deletion import delete_card as delete_card_service

router = APIRouter(prefix="/cards", tags=["Cards"])


def _card_read(card, active_field_ids: set[uuid.UUID]) -> CardRead:
    """Dense over active_field_ids regardless of what rows actually exist —
    every active field gets a key, "" if there's no row for it."""
    existing = {v.field_def_id: v.value for v in card.values if v.field_def_id in active_field_ids}
    return CardRead(
        id=card.id,
        deck_id=card.deck_id,
        created_at=card.created_at,
        last_activity_at=card.last_activity_at,
        values={field_id: existing.get(field_id, "") for field_id in active_field_ids},
    )


@router.post("", response_model=CardRead, status_code=201)
def create_card(db: SessionDep, current_user: CurrentUserDep, card: CardCreate):
    try:
        [new_card] = create_cards(db, current_user.id, card.deck_id, [card.values])
    except ThingNotFound as e:
        raise HTTPException(status_code=404, detail="Deck not found") from e
    except CardValuesError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    # A new card has a value for every active field.
    return _card_read(new_card, {value.field_def_id for value in new_card.values})


@router.get("", response_model=list[CardRead], status_code=200)
def read_cards(db: SessionDep, current_user: ViewerDep, deck_id: uuid.UUID):
    if not db_read_deck(db, deck_id, current_user.id):
        raise HTTPException(status_code=404, detail="Deck not found")
    active_field_ids = {fd.id for fd in db_read_field_defs(db, deck_id, current_user.id)}
    return [
        _card_read(card, active_field_ids)
        for card in db_read_cards_for_deck(db, deck_id, current_user.id)
    ]


@router.get("/{card_id}", response_model=CardRead, status_code=200)
def read_card(db: SessionDep, current_user: ViewerDep, card_id: uuid.UUID):
    card = db_read_card(db, card_id, current_user.id)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    active_field_ids = {fd.id for fd in db_read_field_defs(db, card.deck_id, current_user.id)}
    return _card_read(card, active_field_ids)


@router.patch("/{card_id}", response_model=CardRead, status_code=200)
def update_card(
    db: SessionDep, current_user: CurrentUserDep, card_id: uuid.UUID, payload: CardUpdate
):
    card = db_read_card(db, card_id, current_user.id)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    active_field_ids = {fd.id for fd in db_read_field_defs(db, card.deck_id, current_user.id)}
    try:
        reject_unknown_fields(payload.values, active_field_ids)
    except CardValuesError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    # Merge semantics: only the keys present in the payload change. Computed
    # here, before writing, so an update that would leave the card all-blank can be
    # rejected instead of applied — delete it instead.
    existing = {v.field_def_id: v.value for v in card.values if v.field_def_id in active_field_ids}
    merged = {**existing, **payload.values}
    if all(is_blank(merged.get(field_id, "")) for field_id in active_field_ids):
        raise HTTPException(status_code=422, detail="card has no values")

    deck = db_read_deck(db, card.deck_id, current_user.id)
    assert deck is not None, "a card's deck always exists"
    touch(db, card, deck)
    updated_card = db_update_card_values(db, card, payload.values)
    return _card_read(updated_card, active_field_ids)


@router.delete("/{card_id}", status_code=204)
def delete_card(db: SessionDep, current_user: CurrentUserDep, card_id: uuid.UUID):
    card = db_read_card(db, card_id, current_user.id)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    delete_card_service(db, get_mastery_strategy(), current_user.id, card)
