import threading

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, func, select

from app.clerk_oauth import ClerkClient, ClerkProof
from app.clerk_users import ClerkUnavailable
from app.config import settings
from app.database_ops.assistant_token import (
    db_read_assistant_tokens,
    db_stage_keep_assistant_token,
)
from app.models.app_user import AppUser
from app.models.assistant import Assistant, AssistantStep
from app.models.assistant_token import AssistantToken
from app.services import assistant as assistant_service
from app.services.assistant import AdmittedAssistant, StepTooLow, admit, require_step
from tests.conftest import engine


class FakeClerk:
    """What Clerk answers `admit`: the proofs it confirms, by token, and its clients, by id."""

    def __init__(self):
        self.proofs: dict[str, ClerkProof] = {}
        self.clients: dict[str, ClerkClient] = {}
        self.clients_read: list[str] = []

    def issue(
        self,
        token: str,
        client_id: str = "client_a",
        name: str = "Claude",
        *,
        user: str = "user_abc",
        scopes=("decks", "offline_access"),
        addresses=(settings.assistants_url,),
    ) -> str:
        self.proofs[token] = ClerkProof(
            token, client_id, user, frozenset(scopes), frozenset(addresses)
        )
        self.clients[client_id] = ClerkClient(f"oa_{client_id}", client_id, name)
        return token

    def read_proof(self, token: str) -> ClerkProof | None:
        return self.proofs.get(token)

    def read_client(self, client_id: str) -> ClerkClient:
        self.clients_read.append(client_id)
        return self.clients[client_id]


@pytest.fixture
def clerk(monkeypatch):
    fake = FakeClerk()
    monkeypatch.setattr(assistant_service, "read_proof", fake.read_proof)
    monkeypatch.setattr(assistant_service, "read_client", fake.read_client)
    return fake


def _rows(db, model) -> list:
    db.expire_all()
    return list(db.exec(select(model).order_by(col(model.created_at))).all())


def _counts(db) -> tuple[int, int, int]:
    """How many rows `app_user`, `assistant` and `assistant_token` hold."""
    return tuple(
        db.exec(select(func.count()).select_from(model)).one()
        for model in (AppUser, Assistant, AssistantToken)
    )


class TestFirstCall:
    def test_makes_the_user_one_assistant_on_make_and_one_kept_proof(self, db, clerk):
        admission = admit(db, clerk.issue("oat_1"))

        [user], [assistant], [kept] = (_rows(db, m) for m in (AppUser, Assistant, AssistantToken))
        assert (user.clerk_user_id, user.timezone) == ("user_abc", "UTC")
        assert user.last_unnamed_assistant_number == 0
        assert (assistant.user_id, assistant.name) == (user.id, "Claude")
        assert (assistant.step, assistant.unnamed_number) == ("make", None)
        assert (kept.user_id, kept.client_id, kept.token) == (user.id, "client_a", "oat_1")
        assert kept.assistant_id == assistant.id
        assert admission.proof == clerk.proofs["oat_1"]
        assert admission.for_this_server
        assert admission.assistant == AdmittedAssistant(user.id, assistant.id)

    def test_a_user_flashy_knows_keeps_their_row_and_zone(self, db, clerk):
        db.add(AppUser(clerk_user_id="user_abc", timezone="Europe/London"))
        db.commit()

        assert admit(db, clerk.issue("oat_1")).assistant is not None

        [user] = _rows(db, AppUser)
        assert user.timezone == "Europe/London"

    def test_a_second_client_with_a_connected_name_joins_its_row_and_keeps_its_step(
        self, db, clerk
    ):
        first = admit(db, clerk.issue("oat_1", "client_a")).assistant
        db.get(Assistant, first.assistant_id).step = AssistantStep.change
        db.commit()

        second = admit(db, clerk.issue("oat_2", "client_b")).assistant

        assert second == first
        [assistant] = _rows(db, Assistant)
        assert assistant.step == "change"
        assert {t.client_id: t.assistant_id for t in _rows(db, AssistantToken)} == {
            "client_a": assistant.id,
            "client_b": assistant.id,
        }

    def test_one_name_of_two_users_is_two_assistants(self, db, clerk):
        first = admit(db, clerk.issue("oat_1", user="user_a")).assistant
        second = admit(db, clerk.issue("oat_2", user="user_b")).assistant

        assert first.user_id != second.user_id
        assert first.assistant_id != second.assistant_id

    def test_a_name_is_kept_exactly_as_clerk_records_it(self, db, clerk):
        admit(db, clerk.issue("oat_1", name=" Claude "))

        assert [a.name for a in _rows(db, Assistant)] == [" Claude "]

    def test_clients_that_gave_no_name_are_numbered_and_no_number_comes_back(self, db, clerk):
        admit(db, clerk.issue("oat_1", "client_a", name=""))
        admit(db, clerk.issue("oat_2", "client_b", name="  "))
        third = admit(db, clerk.issue("oat_3", "client_c", name="client_c")).assistant
        assert [(a.name, a.unnamed_number) for a in _rows(db, Assistant)] == [
            ("client_a", 1),
            ("client_b", 2),
            ("client_c", 3),
        ]

        db.delete(db.get(Assistant, third.assistant_id))
        db.commit()
        admit(db, clerk.issue("oat_4", "client_d", name=""))

        assert [a.unnamed_number for a in _rows(db, Assistant)] == [1, 2, 4]
        assert _rows(db, AppUser)[0].last_unnamed_assistant_number == 4

    def test_clerk_unable_to_name_the_client_refuses_and_leaves_no_assistant(
        self, db, clerk, monkeypatch
    ):
        def unavailable(client_id):
            raise ClerkUnavailable("Clerk's GET /oauth_applications answered 500")

        monkeypatch.setattr(assistant_service, "read_client", unavailable)

        assert admit(db, clerk.issue("oat_1")) is None
        assert _counts(db) == (1, 0, 0)


class TestLaterCall:
    def test_a_refreshed_proof_is_kept_with_the_same_assistant_and_no_client_is_read(
        self, db, clerk
    ):
        first = admit(db, clerk.issue("oat_1")).assistant
        clerk.clients_read.clear()

        assert admit(db, clerk.issue("oat_2")).assistant == first

        assert clerk.clients_read == []
        assert {t.token: t.assistant_id for t in _rows(db, AssistantToken)} == {
            "oat_1": first.assistant_id,
            "oat_2": first.assistant_id,
        }

    def test_a_kept_proof_called_again_writes_nothing(self, db, clerk):
        first = admit(db, clerk.issue("oat_1"))

        assert admit(db, "oat_1") == first
        assert _counts(db) == (1, 1, 1)

    def test_a_kept_proof_clerk_no_longer_confirms_is_refused(self, db, clerk):
        admit(db, clerk.issue("oat_1"))
        del clerk.proofs["oat_1"]

        assert admit(db, "oat_1") is None

    def test_a_kept_proof_with_no_assistant_refuses_every_proof_of_its_client(self, db, clerk):
        admitted = admit(db, clerk.issue("oat_1")).assistant
        db.delete(db.get(Assistant, admitted.assistant_id))
        db.commit()

        assert admit(db, "oat_1") is None
        assert admit(db, clerk.issue("oat_2")) is None

        assert [t.token for t in _rows(db, AssistantToken)] == ["oat_1"]
        assert _rows(db, Assistant) == []

    def test_an_assistant_disconnected_during_the_call_is_refused(self, db, clerk, monkeypatch):
        admitted = admit(db, clerk.issue("oat_1")).assistant

        def read_then_disconnect(session, user_id, client_id):
            kept = [
                AssistantToken(token=t.token, assistant_id=t.assistant_id)
                for t in db_read_assistant_tokens(session, user_id, client_id)
            ]
            with Session(engine) as other:
                other.delete(other.get(Assistant, admitted.assistant_id))
                other.commit()
            return kept

        monkeypatch.setattr(assistant_service, "db_read_assistant_tokens", read_then_disconnect)

        assert admit(db, clerk.issue("oat_2")) is None
        assert [t.token for t in _rows(db, AssistantToken)] == ["oat_1"]


class TestAProofThatOpensNothing:
    def test_one_clerk_does_not_confirm_leaves_no_row(self, db, clerk):
        assert admit(db, "oat_unknown") is None
        assert _counts(db) == (0, 0, 0)

    @pytest.mark.parametrize(
        "addresses",
        [(), ("https://other.example/mcp",), (f"{settings.assistants_url}/more",)],
        ids=["none", "another", "longer"],
    )
    def test_one_for_another_address_leaves_no_row(self, db, clerk, addresses):
        admission = admit(db, clerk.issue("oat_1", addresses=addresses))

        assert not admission.for_this_server
        assert admission.assistant is None
        assert _counts(db) == (0, 0, 0)

    def test_one_without_decks_leaves_no_row(self, db, clerk):
        admission = admit(db, clerk.issue("oat_1", scopes=("offline_access",)))

        assert admission.for_this_server
        assert admission.assistant is None
        assert _counts(db) == (0, 0, 0)

    def test_a_trailing_slash_is_no_other_address(self, db, clerk):
        token = clerk.issue("oat_1", addresses=(f"{settings.assistants_url}/",))

        assert admit(db, token).assistant is not None


class TestTwoCallsAtOnce:
    def _admit_together(self, clerk, monkeypatch, tokens) -> list:
        """Admits each token in a thread and a session of its own, every one holding at
        `read_client` until all have found no proof kept."""
        together = threading.Barrier(len(tokens), timeout=10)

        def read_client_together(client_id):
            together.wait()
            return clerk.clients[client_id]

        monkeypatch.setattr(assistant_service, "read_client", read_client_together)
        admissions: list = [None] * len(tokens)

        def call(index, token):
            with Session(engine) as session:
                admissions[index] = admit(session, token)

        threads = [threading.Thread(target=call, args=item) for item in enumerate(tokens)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=20)
        return admissions

    @pytest.mark.parametrize("name, number", [("", 1), ("Claude", 0)], ids=["unnamed", "named"])
    def test_first_calls_of_one_client_make_one_assistant(
        self, db, clerk, monkeypatch, name, number
    ):
        tokens = [clerk.issue("oat_1", name=name), clerk.issue("oat_2", name=name)]

        first, second = self._admit_together(clerk, monkeypatch, tokens)

        [assistant] = _rows(db, Assistant)
        assert first.assistant == second.assistant
        assert first.assistant.assistant_id == assistant.id
        assert assistant.unnamed_number == (number or None)
        assert {t.token: t.assistant_id for t in _rows(db, AssistantToken)} == {
            "oat_1": assistant.id,
            "oat_2": assistant.id,
        }
        assert _rows(db, AppUser)[0].last_unnamed_assistant_number == number

    def test_one_proof_is_kept_once(self, db, clerk, monkeypatch):
        token = clerk.issue("oat_1")

        first, second = self._admit_together(clerk, monkeypatch, [token, token])

        assert first == second
        assert first.assistant is not None
        assert _counts(db) == (1, 1, 1)


class TestRequireStep:
    @pytest.mark.parametrize("held", list(AssistantStep))
    @pytest.mark.parametrize("needed", list(AssistantStep))
    def test_passes_for_the_step_and_those_before_it_alone(self, db, existing_user, held, needed):
        assistant = Assistant(user_id=existing_user.id, name="Claude", step=held)
        db.add(assistant)
        db.commit()
        caller = AdmittedAssistant(existing_user.id, assistant.id)

        if held.includes(needed):
            require_step(db, caller, needed)
            return
        with pytest.raises(StepTooLow) as refusal:
            require_step(db, caller, needed)
        assert refusal.value.code == "step_too_low"
        assert (refusal.value.needed, refusal.value.held) == (needed, held)

    def test_a_step_moved_since_the_admission_holds(self, db, clerk):
        caller = admit(db, clerk.issue("oat_1")).assistant
        loaded = db.get(Assistant, caller.assistant_id)
        assert loaded.step == "make"
        with Session(engine) as other:
            other.get(Assistant, caller.assistant_id).step = AssistantStep.read
            other.commit()

        with pytest.raises(StepTooLow):
            require_step(db, caller, AssistantStep.make)

    def test_a_row_that_is_gone_raises_lookup_error(self, db, clerk):
        caller = admit(db, clerk.issue("oat_1")).assistant
        db.delete(db.get(Assistant, caller.assistant_id))
        db.commit()

        with pytest.raises(LookupError):
            require_step(db, caller, AssistantStep.read)

    def test_another_users_assistant_raises_lookup_error(self, db, clerk, existing_user):
        caller = admit(db, clerk.issue("oat_1")).assistant

        with pytest.raises(LookupError):
            require_step(
                db, AdmittedAssistant(existing_user.id, caller.assistant_id), AssistantStep.read
            )


def test_an_error_keeping_a_proof_does_not_hold_the_token(db, existing_user):
    with pytest.raises(IntegrityError) as error:
        db_stage_keep_assistant_token(
            db, existing_user.id, "client_a", "oat_secret", assistant_id=existing_user.id
        )

    assert "fk_assistant_token_assistant_id_assistant" in str(error.value)
    assert "oat_secret" not in str(error.value)
