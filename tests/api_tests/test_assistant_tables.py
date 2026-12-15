import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import func, select

from app.models.assistant import Assistant, AssistantStep
from app.models.assistant_token import AssistantToken


def _refused(db, constraint: str, *rows: Assistant) -> None:
    db.add_all(rows)
    with pytest.raises(IntegrityError, match=f'"{constraint}"'):
        db.commit()
    db.rollback()


def test_an_assistant_starts_on_make(db, existing_user):
    assistant = Assistant(user_id=existing_user.id, name="Claude")
    db.add(assistant)
    db.commit()
    db.refresh(assistant)

    assert assistant.step == AssistantStep.make
    assert assistant.unnamed_number is None


def test_a_second_row_of_one_user_and_name_is_refused(db, existing_user):
    _refused(
        db,
        "uq_assistant_user_id",
        Assistant(user_id=existing_user.id, name="Claude"),
        Assistant(user_id=existing_user.id, name="Claude"),
    )


def test_a_second_row_of_one_user_and_number_is_refused(db, existing_user):
    _refused(
        db,
        "uq_assistant_user_id_unnamed_number",
        Assistant(user_id=existing_user.id, name="client_a", unnamed_number=1),
        Assistant(user_id=existing_user.id, name="client_b", unnamed_number=1),
    )


def test_two_rows_of_one_user_with_no_number_both_stand(db, existing_user):
    db.add(Assistant(user_id=existing_user.id, name="Claude"))
    db.add(Assistant(user_id=existing_user.id, name="ChatGPT"))
    db.commit()

    assert db.exec(select(func.count()).select_from(Assistant)).one() == 2


def test_two_users_hold_one_name_and_one_number_each(db, existing_user, other_user):
    for user in (existing_user, other_user):
        db.add(Assistant(user_id=user.id, name="client_a", unnamed_number=1))
    db.commit()

    assert db.exec(select(func.count()).select_from(Assistant)).one() == 2


def test_a_step_outside_the_four_is_refused(db, existing_user):
    _refused(
        db,
        "ck_assistant_step_valid",
        Assistant(user_id=existing_user.id, name="Claude", step="own"),
    )


def test_deleting_an_assistant_leaves_its_token_with_no_assistant(db, existing_user):
    assistant = Assistant(user_id=existing_user.id, name="Claude")
    db.add(assistant)
    db.flush()
    token = AssistantToken(
        user_id=existing_user.id,
        client_id="client_abc",
        token="oat_abc",
        assistant_id=assistant.id,
    )
    db.add(token)
    db.commit()

    db.delete(assistant)
    db.commit()
    db.refresh(token)

    assert token.assistant_id is None


# Each step with every step it includes, written out rather than worked out from the order.
INCLUDED = {
    "read": {"read"},
    "make": {"read", "make"},
    "change": {"read", "make", "change"},
    "delete": {"read", "make", "change", "delete"},
}


@pytest.mark.parametrize("step", list(AssistantStep))
@pytest.mark.parametrize("needed", list(AssistantStep))
def test_a_step_includes_itself_and_those_before_it(step, needed):
    assert step.includes(needed) is (needed.value in INCLUDED[step.value])
