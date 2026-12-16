import uuid
from collections.abc import Sequence

from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import StatementError
from sqlmodel import Session, col, select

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


def db_read_assistant_tokens_left(
    db: Session, user_id: uuid.UUID, client_id: str
) -> Sequence[AssistantToken]:
    """The proofs kept for the user and the client that have no assistant, oldest first."""
    return db.exec(
        select(AssistantToken)
        .where(
            AssistantToken.user_id == user_id,
            AssistantToken.client_id == client_id,
            col(AssistantToken.assistant_id).is_(None),
        )
        .order_by(col(AssistantToken.created_at), AssistantToken.id)
    ).all()


def db_read_client_ids_of_assistant(
    db: Session, user_id: uuid.UUID, assistant_id: uuid.UUID
) -> Sequence[str]:
    """Each client id the proofs kept from the user's assistant bear, once."""
    return db.exec(
        select(AssistantToken.client_id)
        .where(AssistantToken.user_id == user_id, AssistantToken.assistant_id == assistant_id)
        .distinct()
    ).all()


def db_delete_assistant_token(db: Session, user_id: uuid.UUID, token_id: uuid.UUID) -> None:
    """Deletes one of the user's kept proofs and commits; nothing when it is gone already."""
    db.execute(
        delete(AssistantToken).where(
            col(AssistantToken.id) == token_id, col(AssistantToken.user_id) == user_id
        )
    )
    db.commit()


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
