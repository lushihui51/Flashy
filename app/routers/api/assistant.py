import uuid

from fastapi import APIRouter, HTTPException

from app.config import settings
from app.database import SessionDep
from app.database_ops.assistant import (
    db_delete_assistant,
    db_read_assistants,
    db_update_assistant_step,
)
from app.dependencies import CurrentUserDep, ViewerDep
from app.models.assistant_payloads import AssistantsRead, AssistantUpdate

router = APIRouter(prefix="/assistants", tags=["Assistant"])


@router.get("", response_model=AssistantsRead, status_code=200)
def get_assistants(db: SessionDep, current_user: ViewerDep):
    return AssistantsRead(
        assistants_url=settings.assistants_url,
        assistants=db_read_assistants(db, current_user.id),
    )


@router.patch("/{assistant_id}", status_code=204)
def patch_assistant(
    db: SessionDep, current_user: CurrentUserDep, assistant_id: uuid.UUID, payload: AssistantUpdate
):
    """Moves the assistant to the step, which holds from its next call. 404 for an unknown or
    foreign assistant."""
    if not db_update_assistant_step(db, current_user.id, assistant_id, payload.step):
        raise HTTPException(status_code=404, detail="Assistant not found")


@router.delete("/{assistant_id}", status_code=204)
def delete_assistant(db: SessionDep, current_user: CurrentUserDep, assistant_id: uuid.UUID):
    """Disconnects the assistant, whose next call is refused. 404 for an unknown or foreign
    assistant."""
    if not db_delete_assistant(db, current_user.id, assistant_id):
        raise HTTPException(status_code=404, detail="Assistant not found")
