import uuid
from collections.abc import Sequence

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import StatementError
from sqlmodel import Session, select

from app.models.assistant_token import AssistantToken


def db_read_assistant_tokens(
    db: Session, user_id: uuid.UUID, client_id: str
) -> Sequence[AssistantToken]:
    """Every proof kept for the user and the client, in no order."""
    return db.exec(
        select(AssistantToken).where(
            AssistantToken.user_id == user_id, AssistantToken.client_id == client_id
        )
    ).all()


def db_stage_keep_assistant_token(
    db: Session, user_id: uuid.UUID, client_id: str, token: str, assistant_id: uuid.UUID
) -> None:
    """Keeps a proof with its assistant, or does nothing when it is kept already. Raises
    `IntegrityError` when the assistant is gone. No error it raises holds the token. No
    commit."""
    stmt = insert(AssistantToken).values(
        user_id=user_id, client_id=client_id, token=token, assistant_id=assistant_id
    )
    try:
        db.execute(stmt.on_conflict_do_nothing(index_elements=["token"]))
    except StatementError as error:
        # An error's text holds its statement's parameters, and is logged wherever it ends.
        error.hide_parameters = True
        raise
