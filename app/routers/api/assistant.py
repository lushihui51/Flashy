import uuid
from collections.abc import Sequence

from fastapi import APIRouter, BackgroundTasks, HTTPException
from sqlmodel import Session

from app.config import settings
from app.database import SessionDep, engine
from app.database_ops.assistant import (
    db_delete_assistant,
    db_read_assistants,
    db_update_assistant_step,
)
from app.database_ops.assistant_token import db_read_client_ids_of_assistant
from app.dependencies import CurrentUserDep, ViewerDep
from app.models.assistant_payloads import AssistantsRead, AssistantUpdate
from app.services.assistant import hand_back_proofs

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


def _hand_back(user_id: uuid.UUID, client_ids: Sequence[str]) -> None:
    """Hands back to Clerk what is kept of a disconnected assistant, in a session of its own.
    What Clerk does not confirm is handed back again at that assistant's next call."""
    with Session(engine) as db:
        for client_id in client_ids:
            hand_back_proofs(db, user_id, client_id)


@router.delete("/{assistant_id}", status_code=204)
def delete_assistant(
    db: SessionDep,
    current_user: CurrentUserDep,
    assistant_id: uuid.UUID,
    after_response: BackgroundTasks,
):
    """Disconnects the assistant, whose next call is refused. 404 for an unknown or foreign
    assistant."""
    user_id = current_user.id
    # Read first, since the proofs lose their assistant with its row.
    client_ids = db_read_client_ids_of_assistant(db, user_id, assistant_id)
    if not db_delete_assistant(db, user_id, assistant_id):
        raise HTTPException(status_code=404, detail="Assistant not found")
    # Clerk can take seconds to answer, or not answer, and the user waits for neither (ADR 148).
    after_response.add_task(_hand_back, user_id, client_ids)
