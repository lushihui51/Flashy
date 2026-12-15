import uuid
from dataclasses import dataclass

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.clerk_oauth import DECKS_SCOPE, ClerkClient, ClerkProof, read_client, read_proof
from app.clerk_users import ClerkUnavailable
from app.config import settings
from app.database_ops.app_user import db_stage_take_unnamed_assistant_number
from app.database_ops.assistant import (
    db_read_assistant_by_name,
    db_read_assistant_step,
    db_stage_create_assistant,
)
from app.database_ops.assistant_token import (
    db_read_assistant_tokens,
    db_stage_keep_assistant_token,
)
from app.models.app_user import DEFAULT_TIMEZONE
from app.models.assistant import AssistantStep
from app.refusals import Refusal
from app.services.app_user import resolve_app_user


@dataclass(frozen=True)
class AdmittedAssistant:
    user_id: uuid.UUID
    assistant_id: uuid.UUID


@dataclass(frozen=True)
class Admission:
    """A proof Clerk confirmed. `assistant` is None, and nothing was written, when the proof was
    issued for another address or lacks the scope `decks`."""

    proof: ClerkProof
    for_this_server: bool
    assistant: AdmittedAssistant | None


class StepTooLow(Refusal):
    """Code `step_too_low`. `needed` is the tool's step and `held` the assistant's."""

    needed: AssistantStep
    held: AssistantStep

    def __init__(self, needed: AssistantStep, held: AssistantStep) -> None:
        super().__init__(
            "step_too_low", f"the assistant is on {held.value}, and this needs {needed.value}"
        )
        self.needed = needed
        self.held = held


def _is_for_this_server(proof: ClerkProof) -> bool:
    here = settings.assistants_url.removesuffix("/")
    return any(address.removesuffix("/") == here for address in proof.addresses)


def _connect(db: Session, user_id: uuid.UUID, client: ClerkClient, token: str) -> uuid.UUID:
    """Keeps the first proof of a new approval with the user's assistant of the client's name,
    made if there is none, and commits. Returns the assistant's id. Raises `IntegrityError`
    when another call made or deleted that assistant meanwhile."""
    gave_no_name = not client.name.strip() or client.name == client.client_id
    name = client.client_id if gave_no_name else client.name
    assistant = db_read_assistant_by_name(db, user_id, name)
    if assistant is None:
        number = db_stage_take_unnamed_assistant_number(db, user_id) if gave_no_name else None
        assistant = db_stage_create_assistant(db, user_id, name, number)
    assistant_id = assistant.id
    db_stage_keep_assistant_token(db, user_id, client.client_id, token, assistant_id)
    db.commit()
    return assistant_id


def admit(db: Session, token: str) -> Admission | None:
    """Admits the caller of one call by its proof, keeping the proof. None when the call is to be
    refused: Clerk does not confirm the proof, the assistant it was issued to is disconnected and
    its old approvals have not all ended, or Clerk cannot say who a new approval's client is."""
    proof = read_proof(token)
    if proof is None:
        return None
    for_this_server = _is_for_this_server(proof)
    if not for_this_server or DECKS_SCOPE not in proof.scopes:
        return Admission(proof, for_this_server, assistant=None)

    user_id = resolve_app_user(db, proof.clerk_user_id, DEFAULT_TIMEZONE).id
    kept = db_read_assistant_tokens(db, user_id, proof.client_id)
    if kept:
        # A good proof here can still come from an approval its user ended by disconnecting the
        # assistant, so it connects nothing (ADR 149).
        if any(row.assistant_id is None for row in kept):
            return None
        assistant_id = kept[0].assistant_id
        if all(row.token != token for row in kept):
            try:
                db_stage_keep_assistant_token(db, user_id, proof.client_id, token, assistant_id)
            except IntegrityError:
                # The user disconnected the assistant since the proofs were read.
                db.rollback()
                return None
            db.commit()
    else:
        try:
            client = read_client(proof.client_id)
        except ClerkUnavailable:
            return None
        try:
            assistant_id = _connect(db, user_id, client, token)
        except IntegrityError:
            # Another first call made the assistant in between, or its user disconnected it. The
            # rollback gives back a number taken here, and the second try starts from the rows
            # as they now are.
            db.rollback()
            assistant_id = _connect(db, user_id, client, token)
    return Admission(proof, for_this_server, AdmittedAssistant(user_id, assistant_id))


def require_step(db: Session, caller: AdmittedAssistant, needed: AssistantStep) -> None:
    """Raises StepTooLow when the assistant's row stands on a step below `needed`, and a plain
    LookupError when the row has gone since the call was admitted."""
    held = db_read_assistant_step(db, caller.user_id, caller.assistant_id)
    if held is None:
        raise LookupError(f"assistant {caller.assistant_id} not found")
    if not held.includes(needed):
        raise StepTooLow(needed=needed, held=held)
