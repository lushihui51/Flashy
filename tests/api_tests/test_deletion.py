"""Service tests for compute_deletion_impact + apply_deletion — calling the pair
directly and committing, the same way delete_deck/delete_fields/delete_cards do
internally. review_log.card_id/field_def_id are NOT NULL ON DELETE CASCADE: a deleted
card's or field's review rows are gone entirely, never left behind with a nulled
reference."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import desc
from sqlmodel import col, select

from app.mastery.ema import EmaStrategy
from app.mastery.types import FieldMasteryState, MasteryUpdate, ReviewGroup, ReviewSide
from app.models.card import Card
from app.models.card_field_value import CardFieldValue
from app.models.deck import Deck
from app.models.field_def import FieldDef, FieldType
from app.models.mastery_log import MasteryLog
from app.models.practice import Practice
from app.models.practice_configuration import PracticeConfiguration
from app.models.review_log import ReviewLog
from app.models.run import Run, RunStatus
from app.models.run_card import RunCard, RunCardStatus
from app.models.run_configuration import RunConfiguration
from app.services.deletion import apply_deletion, compute_deletion_impact
from app.services.mastery import record_review_group


def _field(db, deck_id, name, position, field_type=FieldType.text):
    fd = FieldDef(deck_id=deck_id, name=name, type=field_type, position=position)
    db.add(fd)
    db.commit()
    db.refresh(fd)
    return fd


def _card(db, deck_id, field_ids, prefix="card"):
    card = Card(deck_id=deck_id)
    db.add(card)
    db.flush()
    for fid in field_ids:
        db.add(CardFieldValue(card_id=card.id, field_def_id=fid, value=f"{prefix}-{fid}"))
    db.commit()
    db.refresh(card)
    return card


def _arrays(prompt_ids, answer_ids, pool_p_ids=(), pool_a_ids=()):
    return {
        "prompt_field_ids": list(prompt_ids),
        "answer_field_ids": list(answer_ids),
        "prompt_pool_ids": list(pool_p_ids),
        "prompt_pool_counts": [1] if pool_p_ids else [],
        "answer_pool_ids": list(pool_a_ids),
        "answer_pool_counts": [1] if pool_a_ids else [],
    }


def _practice(db, user_id, name):
    practice = Practice(user_id=user_id, name=name)
    db.add(practice)
    db.commit()
    db.refresh(practice)
    return practice


def _config(db, practice_id, deck_id, prompt_ids, answer_ids, pool_p_ids=(), pool_a_ids=()):
    config = PracticeConfiguration(
        practice_id=practice_id,
        deck_id=deck_id,
        **_arrays(prompt_ids, answer_ids, pool_p_ids, pool_a_ids),
    )
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


def _run(db, practice_id, status=RunStatus.active):
    run = Run(practice_id=practice_id, status=status)
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def _run_card(db, run_id, card_id, position, prompt_ids, answer_ids):
    rc = RunCard(
        run_id=run_id,
        card_id=card_id,
        position=position,
        prompts=list(prompt_ids),
        answers=list(answer_ids),
        status=RunCardStatus.passed,
    )
    db.add(rc)
    db.commit()
    db.refresh(rc)
    return rc


def _copy(db, run_id, deck_id, prompt_ids, answer_ids, pool_p_ids=(), pool_a_ids=()):
    copy = RunConfiguration(
        run_id=run_id, deck_id=deck_id, **_arrays(prompt_ids, answer_ids, pool_p_ids, pool_a_ids)
    )
    db.add(copy)
    db.commit()
    db.refresh(copy)
    return copy


def test_deck_deletion_closure_and_a_two_deck_run_keeps_its_other_copy(
    db, existing_user
):
    strategy = EmaStrategy()

    user_id = existing_user.id
    deck1 = Deck(user_id=user_id, name="D1")
    deck2 = Deck(user_id=user_id, name="D2")
    db.add_all([deck1, deck2])
    db.commit()
    db.refresh(deck1)
    db.refresh(deck2)
    deck1_id, deck2_id = deck1.id, deck2.id
    d1_front = _field(db, deck1_id, "front", 0)
    d1_back = _field(db, deck1_id, "back", 1)
    d1_card = _card(db, deck1_id, [d1_front.id, d1_back.id])
    d1_card_id = d1_card.id
    record_review_group(
        db,
        strategy,
        existing_user.id,
        ReviewGroup(
            review_group_id=uuid.uuid4(),
            card_id=d1_card_id,
            reviewed_at=datetime.now(UTC),
            ratings=((d1_back.id, 4),),
            shown_prompt_ids=(d1_front.id,),
        ),
        None,
    )
    db.commit()
    d2_front = _field(db, deck2_id, "front", 0)
    d2_back = _field(db, deck2_id, "back", 1)
    _card(db, deck2_id, [d2_front.id, d2_back.id])
    only_deck1 = _practice(db, user_id, "only deck1")
    only_deck1_id = only_deck1.id
    config_id = _config(db, only_deck1_id, deck1_id, [d1_front.id], [d1_back.id]).id
    only_deck1_run_id = _run(db, only_deck1_id, RunStatus.completed).id
    _copy(db, only_deck1_run_id, deck1_id, [d1_front.id], [d1_back.id])

    # A survivor deck, and a practice and its run spanning deck1 (about to be deleted)
    # and this survivor deck — not entirely inside the deleted decks, so the run must not
    # be deleted; its survivor copy must be untouched.
    other_deck = Deck(user_id=user_id, name="D3")
    db.add(other_deck)
    db.commit()
    db.refresh(other_deck)
    other_deck_id = other_deck.id
    o_front = _field(db, other_deck_id, "front", 0)
    o_back = _field(db, other_deck_id, "back", 1)
    _card(db, other_deck_id, [o_front.id, o_back.id])

    spanning = _practice(db, user_id, "spanning")
    spanning_id = spanning.id
    _config(db, spanning_id, deck1_id, [d1_front.id], [d1_back.id])
    survivor_config_id = _config(db, spanning_id, other_deck_id, [o_front.id], [o_back.id]).id
    spanning_run_id = _run(db, spanning_id).id
    survivor_copy_id = _copy(db, spanning_run_id, other_deck_id, [o_front.id], [o_back.id]).id
    _copy(db, spanning_run_id, deck1_id, [d1_front.id], [d1_back.id])

    impact = compute_deletion_impact(db, user_id, deck_ids=[deck1_id, deck2_id])
    assert impact.practice_ids == {only_deck1_id, spanning_id}
    assert impact.run_ids == {only_deck1_run_id}
    apply_deletion(db, strategy, impact)
    db.commit()

    assert db.get(Deck, deck1_id) is None
    assert db.get(Deck, deck2_id) is None
    # Each practice loses the deck and stays, with its other decks.
    assert db.get(PracticeConfiguration, config_id) is None
    assert db.get(Practice, only_deck1_id) is not None
    assert db.get(Run, only_deck1_run_id) is None
    assert db.get(Practice, spanning_id) is not None
    assert db.get(PracticeConfiguration, survivor_config_id) is not None
    assert (
        db.exec(select(Card).where(col(Card.deck_id).in_([deck1_id, deck2_id]))).first()
        is None
    )

    # The spanning run itself survives (not entirely inside the deleted decks).
    assert db.get(Run, spanning_run_id) is not None
    surviving_copy = db.get(RunConfiguration, survivor_copy_id)
    assert surviving_copy is not None
    assert surviving_copy.deck_id == other_deck_id
    assert surviving_copy.prompt_field_ids == [o_front.id]

    # No review row references the deleted card either: its rows cascaded with it.
    assert db.exec(select(ReviewLog).where(ReviewLog.card_id == d1_card_id)).first() is None


def test_field_deletion_drops_prompt_influence_scopes_the_scrub_and_prunes_configurations_and_runs(
    db, existing_user
):
    strategy = EmaStrategy()

    user_id = existing_user.id
    deck1 = Deck(user_id=user_id, name="D1")
    db.add(deck1)
    db.commit()
    db.refresh(deck1)
    deck1_id = deck1.id
    p = _field(db, deck1_id, "P", 0)
    a = _field(db, deck1_id, "A", 1)
    b = _field(db, deck1_id, "B", 2)
    p_id, a_id, b_id = p.id, a.id, b.id
    card1 = _card(db, deck1_id, [p_id, a_id, b_id])
    card1_id = card1.id

    base_time = datetime(2026, 3, 1, tzinfo=UTC)

    # Appearance 1 (the one appearance the mastery assertions are about): prompt P
    # shown with answers A rated 3 and B rated 1.
    appearance1 = ReviewGroup(
        review_group_id=uuid.uuid4(),
        card_id=card1_id,
        reviewed_at=base_time,
        ratings=((a_id, 3), (b_id, 1)),
        shown_prompt_ids=(p_id,),
    )
    record_review_group(db, strategy, existing_user.id, appearance1, None)
    db.commit()

    # Appearance 2, same card, later: A rated again, with B shown as a *prompt* this
    # time — sets up the shown_prompt_ids scrub assertion below.
    appearance2 = ReviewGroup(
        review_group_id=uuid.uuid4(),
        card_id=card1_id,
        reviewed_at=base_time + timedelta(minutes=1),
        ratings=((a_id, 4),),
        shown_prompt_ids=(b_id,),
    )
    record_review_group(db, strategy, existing_user.id, appearance2, None)
    db.commit()

    a_before = db.exec(
        select(MasteryLog)
        .where(MasteryLog.card_id == card1_id, MasteryLog.field_def_id == a_id)
        .order_by(desc(MasteryLog.reviewed_at))
    ).first()
    assert a_before is not None
    a_state_before = (a_before.answer_mastery, a_before.answer_review_count)

    # A second, unrelated deck whose review_log row's shown_prompt_ids array is
    # deliberately made to also name B's id — proves the scrub is scoped to deck1's
    # own cards, not to every row anywhere that happens to name B.
    deck2 = Deck(user_id=user_id, name="D2")
    db.add(deck2)
    db.commit()
    db.refresh(deck2)
    deck2_id = deck2.id
    x = _field(db, deck2_id, "X", 0)
    y = _field(db, deck2_id, "Y", 1)
    card2 = _card(db, deck2_id, [x.id, y.id])
    card2_id = card2.id
    other_deck_appearance = ReviewGroup(
        review_group_id=uuid.uuid4(),
        card_id=card2_id,
        reviewed_at=base_time,
        ratings=((y.id, 4),),
        shown_prompt_ids=(b_id,),
    )
    record_review_group(db, strategy, existing_user.id, other_deck_appearance, None)
    db.commit()

    with_b = _practice(db, user_id, "with-b").id
    without_b = _practice(db, user_id, "without-b").id
    only_b = _practice(db, user_id, "only-b").id
    pooled_b = _practice(db, user_id, "pooled-b").id
    config_with_b_id = _config(db, with_b, deck1_id, [p_id], [a_id, b_id]).id
    config_without_b_id = _config(db, without_b, deck1_id, [p_id], [a_id]).id
    config_only_b_id = _config(db, only_b, deck1_id, [p_id], [b_id]).id
    config_pooled_b_id = _config(db, pooled_b, deck1_id, [p_id], [], pool_a_ids=[a_id, b_id]).id
    pooled = db.get(PracticeConfiguration, config_pooled_b_id)
    pooled.answer_pool_counts = [2]
    db.add(pooled)
    db.commit()

    active_run_with_b_id = _run(db, with_b).id
    _copy(db, active_run_with_b_id, deck1_id, [p_id], [a_id, b_id])
    active_run_without_b_id = _run(db, without_b).id
    _copy(db, active_run_without_b_id, deck1_id, [p_id], [a_id])
    completed_run_with_b_id = _run(db, only_b, RunStatus.completed).id
    completed_copy_id = _copy(db, completed_run_with_b_id, deck1_id, [p_id], [b_id]).id
    # Two run cards of the completed run name B, one as a prompt and one as an answer,
    # and a run card of deck2's run names B too, which proves the scrub reaches both
    # arrays and only deck1's cards.
    b_as_prompt_id = _run_card(
        db, completed_run_with_b_id, card1_id, 0, [p_id, b_id], [a_id]
    ).id
    b_as_answer_id = _run_card(
        db, completed_run_with_b_id, card1_id, 1000, [p_id], [a_id, b_id]
    ).id
    deck2_practice = _practice(db, user_id, "deck2").id
    deck2_run_id = _run(db, deck2_practice, RunStatus.completed).id
    _copy(db, deck2_run_id, deck2_id, [x.id], [y.id])
    deck2_card_id = _run_card(db, deck2_run_id, card2_id, 0, [x.id, b_id], [y.id, b_id]).id

    impact = compute_deletion_impact(db, existing_user.id, field_ids=[b_id])
    apply_deletion(db, strategy, impact)
    db.commit()

    # P's latest prompt_mastery is exactly what a single appearance with just A's
    # rating would have produced — B's influence on the shared prompt is gone.
    p_row = db.exec(
        select(MasteryLog)
        .where(MasteryLog.card_id == card1_id, MasteryLog.field_def_id == p_id)
        .order_by(desc(MasteryLog.reviewed_at))
    ).first()
    assert p_row is not None
    expected_prompt = strategy.apply_review(
        None,
        MasteryUpdate(side=ReviewSide.prompt, target_score=strategy.rating_scores[3], breadth=1),
    ).prompt_mastery
    assert p_row.prompt_mastery == pytest.approx(expected_prompt, abs=1e-4)

    # A's own row is unchanged — its answer-side update never depended on B.
    a_after = db.exec(
        select(MasteryLog)
        .where(MasteryLog.card_id == card1_id, MasteryLog.field_def_id == a_id)
        .order_by(desc(MasteryLog.reviewed_at))
    ).first()
    assert a_after is not None
    assert (a_after.answer_mastery, a_after.answer_review_count) == pytest.approx(
        a_state_before
    )

    # B has no mastery_log rows left at all, and no review_log rows either — its
    # own rating from appearance 1 cascaded away with the field.
    assert db.exec(select(MasteryLog).where(MasteryLog.field_def_id == b_id)).first() is None
    assert db.exec(select(ReviewLog).where(ReviewLog.field_def_id == b_id)).first() is None

    # The scrub: B is gone from deck1's own row, while deck2's identical array still
    # names it.
    d1_row = db.exec(
        select(ReviewLog).where(
            ReviewLog.card_id == card1_id,
            ReviewLog.review_group_id == appearance2.review_group_id,
        )
    ).first()
    assert d1_row is not None
    assert b_id not in d1_row.shown_prompt_ids

    d2_row = db.exec(select(ReviewLog).where(ReviewLog.card_id == card2_id)).first()
    assert d2_row is not None
    assert d2_row.shown_prompt_ids == [b_id]

    # Practices' configurations: each loses B, a pool's count is lowered to its size, and
    # one left with a side naming no field takes the deck's starting configuration.
    db.expire_all()
    with_b_config = db.get(PracticeConfiguration, config_with_b_id)
    assert (with_b_config.prompt_field_ids, with_b_config.answer_field_ids) == ([p_id], [a_id])
    without_b_config = db.get(PracticeConfiguration, config_without_b_id)
    assert (without_b_config.prompt_field_ids, without_b_config.answer_field_ids) == ([p_id], [a_id])
    only_b_config = db.get(PracticeConfiguration, config_only_b_id)
    assert (only_b_config.prompt_field_ids, only_b_config.answer_field_ids) == ([p_id], [a_id])
    pooled_config = db.get(PracticeConfiguration, config_pooled_b_id)
    assert (pooled_config.answer_pool_ids, pooled_config.answer_pool_counts) == ([a_id], [1])

    # Runs: the active run naming B is gone; the active run not naming it, and the
    # completed run that does name it, both survive, the completed run's copy losing B
    # with no reset.
    assert db.get(Run, active_run_with_b_id) is None
    assert db.get(Run, active_run_without_b_id) is not None
    assert db.get(Run, completed_run_with_b_id) is not None
    completed_copy = db.get(RunConfiguration, completed_copy_id)
    assert (completed_copy.prompt_field_ids, completed_copy.answer_field_ids) == ([p_id], [])

    # Run cards: deck1's lose B from both arrays, deck2's keeps it.
    b_as_prompt = db.get(RunCard, b_as_prompt_id)
    b_as_answer = db.get(RunCard, b_as_answer_id)
    deck2_card = db.get(RunCard, deck2_card_id)
    assert b_as_prompt is not None and b_as_answer is not None and deck2_card is not None
    assert (b_as_prompt.prompts, b_as_prompt.answers) == ([p_id], [a_id])
    assert (b_as_answer.prompts, b_as_answer.answers) == ([p_id], [a_id])
    assert (deck2_card.prompts, deck2_card.answers) == ([x.id, b_id], [y.id, b_id])


def test_card_deletion_issues_no_mastery_log_statements_beyond_its_own_cascade(
    db, existing_user, mastery_log_statement_counter
):
    strategy = EmaStrategy()

    deck = Deck(user_id=existing_user.id, name="D")
    db.add(deck)
    db.commit()
    db.refresh(deck)
    front = _field(db, deck.id, "front", 0)
    back = _field(db, deck.id, "back", 1)
    card = _card(db, deck.id, [front.id, back.id])

    group = ReviewGroup(
        review_group_id=uuid.uuid4(),
        card_id=card.id,
        reviewed_at=datetime.now(UTC),
        ratings=((back.id, 4),),
        shown_prompt_ids=(front.id,),
    )
    record_review_group(db, strategy, existing_user.id, group, None)
    db.commit()
    assert (
        db.exec(select(MasteryLog).where(MasteryLog.card_id == card.id)).first() is not None
    )

    impact = compute_deletion_impact(db, existing_user.id, card_ids=[card.id])
    mastery_log_statement_counter.reset()
    apply_deletion(db, strategy, impact)
    db.commit()

    assert mastery_log_statement_counter.count == 0
    assert db.get(Card, card.id) is None
    assert db.exec(select(ReviewLog).where(ReviewLog.card_id == card.id)).first() is None
