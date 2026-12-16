import uuid

from sqlalchemy import Date, cast, delete, func, update
from sqlmodel import Session, col, select

from app.models.app_user import AppUser
from app.models.assistant import Assistant, AssistantStep
from app.models.assistant_payloads import AssistantRead


def db_read_assistants(db: Session, user_id: uuid.UUID) -> list[AssistantRead]:
    """The user's connected assistants, most recently connected first, then by id."""
    connected_day = cast(func.timezone(AppUser.timezone, Assistant.created_at), Date)
    rows = db.exec(
        select(Assistant, connected_day)
        .join(AppUser, AppUser.id == Assistant.user_id)
        .where(Assistant.user_id == user_id)
        .order_by(col(Assistant.created_at).desc(), Assistant.id)
    ).all()
    return [
        AssistantRead(
            id=assistant.id,
            name=assistant.name if assistant.unnamed_number is None else None,
            unnamed_number=assistant.unnamed_number,
            step=AssistantStep(assistant.step),
            connected_day=day,
        )
        for assistant, day in rows
    ]


def db_read_assistant_by_name(db: Session, user_id: uuid.UUID, name: str) -> Assistant | None:
    return db.exec(
        select(Assistant).where(Assistant.user_id == user_id, Assistant.name == name)
    ).first()


def db_read_assistant_step(
    db: Session, user_id: uuid.UUID, assistant_id: uuid.UUID
) -> AssistantStep | None:
    """The step the user's assistant stands on in the database now, whatever this session
    loaded of it before. None when the user has no such assistant."""
    step = db.exec(
        select(Assistant.step).where(Assistant.id == assistant_id, Assistant.user_id == user_id)
    ).first()
    return None if step is None else AssistantStep(step)


def db_stage_create_assistant(
    db: Session, user_id: uuid.UUID, name: str, unnamed_number: int | None
) -> Assistant:
    """Adds and flushes an assistant on the step every new one starts on. Raises
    `IntegrityError` when the user already has one with that name or number. No commit."""
    assistant = Assistant(user_id=user_id, name=name, unnamed_number=unnamed_number)
    db.add(assistant)
    db.flush()
    return assistant


def db_update_assistant_step(
    db: Session, user_id: uuid.UUID, assistant_id: uuid.UUID, step: AssistantStep
) -> bool:
    """Writes the step of the user's assistant and commits. False when the user has no such
    assistant."""
    result = db.execute(
        update(Assistant)
        .where(Assistant.id == assistant_id, Assistant.user_id == user_id)
        .values(step=step.value)
    )
    db.commit()
    return result.rowcount > 0


def db_delete_assistant(db: Session, user_id: uuid.UUID, assistant_id: uuid.UUID) -> bool:
    """Deletes the user's assistant and commits; the proofs kept from it stay, with no
    assistant. False when the user has no such assistant."""
    result = db.execute(
        delete(Assistant).where(Assistant.id == assistant_id, Assistant.user_id == user_id)
    )
    db.commit()
    return result.rowcount > 0
