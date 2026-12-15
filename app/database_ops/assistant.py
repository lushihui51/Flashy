import uuid

from sqlmodel import Session, select

from app.models.assistant import Assistant, AssistantStep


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
