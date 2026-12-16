"""The routes Settings reads a user's connected assistants by, moves a step by and disconnects an
assistant by."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.clerk_oauth import ClerkClient, ClerkProof
from app.clerk_users import ClerkUnavailable
from app.config import settings
from app.dependencies import get_current_app_user, get_viewer
from app.main import app
from app.models.app_user import AppUser
from app.models.assistant import Assistant, AssistantStep
from app.models.assistant_token import AssistantToken
from app.services import assistant as assistant_service
from app.services.assistant import AdmittedAssistant, StepTooLow, admit, require_step
from tests.conftest import engine

NOON = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


class FakeClerk:
    """What Clerk answers the handing back of a disconnected assistant's proofs."""

    def __init__(self):
        self.available = True
        self.ends = False
        self.clients_read: list[str] = []
        self.handed_back: list[tuple[str, str]] = []

    def read_client(self, client_id: str) -> ClerkClient:
        self.clients_read.append(client_id)
        if not self.available:
            raise ClerkUnavailable("Clerk's GET /oauth_applications answered 500")
        return ClerkClient(f"oa_{client_id}", client_id, "Claude")

    def end_approval(self, application_id: str, token: str) -> bool:
        self.handed_back.append((application_id, token))
        return self.ends


@pytest.fixture(autouse=True)
def clerk(monkeypatch):
    fake = FakeClerk()
    monkeypatch.setattr(assistant_service, "read_client", fake.read_client)
    monkeypatch.setattr(assistant_service, "end_approval", fake.end_approval)
    return fake


def _connect(db, user, name="Claude", *, created_at=NOON, **columns) -> uuid.UUID:
    assistant = Assistant(user_id=user.id, name=name, created_at=created_at, **columns)
    db.add(assistant)
    db.commit()
    return assistant.id


def _listed(client) -> list[dict]:
    res = client.get("/api/assistants")
    assert res.status_code == 200, res.text
    return res.json()["assistants"]


class TestTheList:
    def test_holds_the_address_and_nothing_else_for_a_user_with_no_assistant(self, client):
        assert client.get("/api/assistants").json() == {
            "assistants_url": settings.assistants_url,
            "assistants": [],
        }

    def test_a_guest_gets_the_address_and_no_assistant(self, client, db, existing_user):
        _connect(db, existing_user)
        db.add(AppUser(clerk_user_id=None))
        db.commit()
        app.dependency_overrides.pop(get_current_app_user)
        app.dependency_overrides.pop(get_viewer)

        res = client.get("/api/assistants")
        assert res.status_code == 200, res.text
        assert res.json() == {"assistants_url": settings.assistants_url, "assistants": []}

    def test_comes_newest_first_then_by_id_and_a_moved_step_moves_no_assistant(
        self, client, db, existing_user
    ):
        older = _connect(db, existing_user, "Older", created_at=NOON - timedelta(days=1))
        twins = [_connect(db, existing_user, f"Twin {n}") for n in range(4)]
        newest = _connect(db, existing_user, "Newest", created_at=NOON + timedelta(seconds=1))
        expected = [str(i) for i in (newest, *sorted(twins), older)]
        assert [a["id"] for a in _listed(client)] == expected

        res = client.patch(f"/api/assistants/{older}", json={"step": "delete"})

        assert res.status_code == 204, res.text
        listed = _listed(client)
        assert [a["id"] for a in listed] == expected
        assert [a["step"] for a in listed] == ["make"] * 5 + ["delete"]

    def test_the_day_is_the_one_it_was_where_the_user_is(self, client, db, existing_user):
        existing_user.timezone = "America/Los_Angeles"
        db.add(existing_user)
        # 23:30 on 30 November in Los Angeles.
        _connect(db, existing_user, created_at=datetime(2026, 12, 1, 7, 30, tzinfo=UTC))

        assert [a["connected_day"] for a in _listed(client)] == ["2026-11-30"]

    def test_a_named_assistant_has_its_name_and_no_number(self, client, db, existing_user):
        assistant_id = _connect(db, existing_user)

        assert _listed(client) == [
            {
                "id": str(assistant_id),
                "name": "Claude",
                "unnamed_number": None,
                "step": "make",
                "connected_day": "2026-11-30",
            }
        ]

    def test_an_unnamed_assistant_has_its_number_and_never_its_client_id(
        self, client, db, existing_user
    ):
        _connect(db, existing_user, "client_secretive", unnamed_number=2)

        res = client.get("/api/assistants")

        [assistant] = res.json()["assistants"]
        assert (assistant["name"], assistant["unnamed_number"]) == (None, 2)
        assert "client_secretive" not in res.text


class TestMovingAStep:
    def test_writes_the_step_and_the_check_on_every_call_follows_it(
        self, client, db, existing_user
    ):
        assistant_id = _connect(db, existing_user)
        other_id = _connect(db, existing_user, "ChatGPT")
        caller = AdmittedAssistant(existing_user.id, assistant_id)

        assert client.patch(f"/api/assistants/{assistant_id}", json={"step": "read"}).content == b""
        with pytest.raises(StepTooLow):
            require_step(db, caller, AssistantStep.make)

        client.patch(f"/api/assistants/{assistant_id}", json={"step": "delete"})
        require_step(db, caller, AssistantStep.delete)

        db.expire_all()
        assert db.get(Assistant, assistant_id).step == "delete"
        assert db.get(Assistant, other_id).step == "make"

    def test_a_step_outside_the_four_is_422(self, client, db, existing_user):
        assistant_id = _connect(db, existing_user)

        res = client.patch(f"/api/assistants/{assistant_id}", json={"step": "share"})

        assert res.status_code == 422
        assert [a["step"] for a in _listed(client)] == ["make"]


class TestDisconnecting:
    def test_takes_the_row_leaves_its_proofs_and_refuses_the_next_call(
        self, client, db, existing_user, monkeypatch
    ):
        def confirm(token: str) -> ClerkProof:
            return ClerkProof(
                token,
                "client_a",
                existing_user.clerk_user_id,
                frozenset({"decks"}),
                frozenset({settings.assistants_url}),
            )

        monkeypatch.setattr(assistant_service, "read_proof", confirm)
        assistant_id = _connect(db, existing_user)
        kept_id = _connect(db, existing_user, "ChatGPT")
        for token, client_id, owner in (
            ("oat_1", "client_a", assistant_id),
            ("oat_2", "client_a", assistant_id),
            ("oat_3", "client_b", kept_id),
        ):
            db.add(
                AssistantToken(
                    user_id=existing_user.id, client_id=client_id, token=token, assistant_id=owner
                )
            )
        db.commit()
        with Session(engine) as session:
            assert admit(session, "oat_1").assistant == AdmittedAssistant(
                existing_user.id, assistant_id
            )

        res = client.delete(f"/api/assistants/{assistant_id}")

        assert (res.status_code, res.content) == (204, b"")
        db.expire_all()
        assert db.exec(select(Assistant.id)).all() == [kept_id]
        assert dict(db.exec(select(AssistantToken.token, AssistantToken.assistant_id)).all()) == {
            "oat_1": None,
            "oat_2": None,
            "oat_3": kept_id,
        }
        with Session(engine) as session:
            assert admit(session, "oat_1") is None
        assert [a["id"] for a in _listed(client)] == [str(kept_id)]


class TestHandingBack:
    @pytest.fixture
    def three_proofs(self, db, existing_user) -> uuid.UUID:
        """An assistant with two proofs of one client and one of another, beside an assistant
        with a proof of its own."""
        assistant_id = _connect(db, existing_user)
        for token, client_id, owner in (
            ("oat_1", "client_a", assistant_id),
            ("oat_2", "client_a", assistant_id),
            ("oat_3", "client_b", assistant_id),
            ("oat_4", "client_c", _connect(db, existing_user, "ChatGPT")),
        ):
            db.add(
                AssistantToken(
                    user_id=existing_user.id, client_id=client_id, token=token, assistant_id=owner
                )
            )
        db.commit()
        return assistant_id

    def _kept(self, db) -> dict[str, bool]:
        """Whether each kept proof has an assistant, by token."""
        db.expire_all()
        return {
            kept.token: kept.assistant_id is not None for kept in db.exec(select(AssistantToken))
        }

    def test_hands_back_each_proof_and_leaves_none(self, client, db, clerk, three_proofs):
        clerk.ends = True

        assert client.delete(f"/api/assistants/{three_proofs}").status_code == 204

        assert sorted(clerk.handed_back) == [
            ("oa_client_a", "oat_1"),
            ("oa_client_a", "oat_2"),
            ("oa_client_b", "oat_3"),
        ]
        assert sorted(clerk.clients_read) == ["client_a", "client_b"]
        assert self._kept(db) == {"oat_4": True}

    def test_with_clerk_unavailable_still_disconnects_and_leaves_all_three(
        self, client, db, clerk, three_proofs
    ):
        clerk.available = False

        assert client.delete(f"/api/assistants/{three_proofs}").status_code == 204

        assert clerk.handed_back == []
        assert self._kept(db) == {"oat_1": False, "oat_2": False, "oat_3": False, "oat_4": True}
        assert [a["name"] for a in _listed(client)] == ["ChatGPT"]

    def test_asks_clerk_only_after_the_response_is_sent(
        self, client, clerk, three_proofs, monkeypatch
    ):
        happened: list[str] = []

        async def recorded_app(scope, receive, send):
            async def recorded_send(message):
                await send(message)
                happened.append(message["type"])

            await app(scope, receive, recorded_send)

        def read_client(client_id: str) -> ClerkClient:
            happened.append("Clerk asked")
            return clerk.read_client(client_id)

        monkeypatch.setattr(assistant_service, "read_client", read_client)

        TestClient(recorded_app).delete(f"/api/assistants/{three_proofs}")

        assert happened == [
            "http.response.start",
            "http.response.body",
            "Clerk asked",
            "Clerk asked",
        ]


@pytest.mark.parametrize("method, body", [("PATCH", {"step": "read"}), ("DELETE", None)])
def test_an_assistant_that_is_missing_is_404(client, method, body):
    res = client.request(method, f"/api/assistants/{uuid.uuid4()}", json=body)

    assert res.status_code == 404
    assert res.json() == {"detail": "Assistant not found"}
