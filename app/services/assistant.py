import uuid
from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.clerk_oauth import (
    DECKS_SCOPE,
    ClerkClient,
    ClerkProof,
    end_approval,
    read_client,
    read_proof,
)
from app.clerk_users import ClerkUnavailable
from app.config import settings
from app.database_ops.app_user import db_stage_take_unnamed_assistant_number
from app.database_ops.assistant import (
    db_read_assistant_by_name,
    db_read_assistant_step,
    db_stage_create_assistant,
)
from app.database_ops.assistant_token import (
    db_delete_assistant_token,
    db_read_assistant_tokens,
    db_read_assistant_tokens_left,
    db_stage_keep_assistant_token,
)
from app.models.app_user import DEFAULT_TIMEZONE
from app.models.assistant import AssistantStep
from app.models.assistant_token import AssistantToken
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


def hand_back_proofs(db: Session, user_id: uuid.UUID, client_id: str) -> bool:
    """Hands back to Clerk every proof kept for the user and client id that has no assistant,
    deletes each one Clerk confirms ended, and answers whether none is left."""
    # Each deletion commits, after which a row read before it would be read again.
    left = [(kept.id, kept.token) for kept in db_read_assistant_tokens_left(db, user_id, client_id)]
    if not left:
        return True
    try:
        application_id = read_client(client_id).application_id
    except ClerkUnavailable:
        return False
    for token_id, token in left:
        if end_approval(application_id, token):
            db_delete_assistant_token(db, user_id, token_id)
    # Read again, since another call may have handed back meanwhile what Clerk did not confirm here.
    return not db_read_assistant_tokens_left(db, user_id, client_id)


def _was_disconnected(kept: Iterable[AssistantToken]) -> bool:
    return any(row.assistant_id is None for row in kept)


def admit(db: Session, token: str) -> Admission | None:
    """Admits the caller of one call by its proof, keeping the proof. None when the call is to be
    refused: Clerk does not confirm the proof, the assistant it was issued to is disconnected and
    its old approvals have not all ended, or Clerk cannot say who a new approval's client is. A call
    of a disconnected assistant first hands its kept proofs back to Clerk."""
    proof = read_proof(token)
    if proof is None:
        return None
    for_this_server = _is_for_this_server(proof)
    if not for_this_server or DECKS_SCOPE not in proof.scopes:
        return Admission(proof, for_this_server, assistant=None)

    user_id = resolve_app_user(db, proof.clerk_user_id, DEFAULT_TIMEZONE).id
    kept = db_read_assistant_tokens(db, user_id, proof.client_id)
    if _was_disconnected(kept):
        # A good proof here can still come from an approval its user ended by disconnecting the
        # assistant. Once every old approval has ended, one that is still good comes from a new
        # approval (ADR 149).
        if not hand_back_proofs(db, user_id, proof.client_id):
            return None
        proof = read_proof(token)
        if proof is None:
            return None
        kept = db_read_assistant_tokens(db, user_id, proof.client_id)
        if _was_disconnected(kept):
            # Another call connected the assistant and its user disconnected it, all meanwhile.
            return None
    if kept:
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
