"""The assistants' server over HTTP, in the app's own process, with Clerk's answers replaced: a
proof is whatever the `clerk` fixture issued."""

import asyncio
import contextlib
import json
import logging
import uuid

import httpx2
import pytest
from fastapi.testclient import TestClient
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from sqlmodel import Session, func, select

from app import assistants_server
from app.assistants_server import DOCUMENT_PATH, MCP_PATH, TOOLS, assistant_tool
from app.clerk_oauth import ClerkClient, ClerkProof
from app.config import settings
from app.main import app
from app.models.assistant import Assistant, AssistantStep
from app.models.assistant_payloads import DeckWhole
from app.models.assistant_token import AssistantToken
from app.models.card_field_value import CardFieldValue
from app.refusals import Refusal, ThingNotFound
from app.services import assistant as assistant_service
from tests.conftest import create_practice, engine

ORIGIN = settings.assistants_url.removesuffix(MCP_PATH)


class FakeClerk:
    """What Clerk answers the proof check: the proofs it confirms, by token."""

    def __init__(self):
        self.proofs: dict[str, ClerkProof] = {}
        self.asked: list[str] = []

    def issue(
        self,
        token: str,
        user,
        *,
        scopes=("decks", "offline_access"),
        addresses=(settings.assistants_url,),
    ) -> str:
        """A proof of `user`'s approval, from a client of its own for each user."""
        self.proofs[token] = ClerkProof(
            token,
            f"client_of_{user.clerk_user_id}",
            user.clerk_user_id,
            frozenset(scopes),
            frozenset(addresses),
        )
        return token

    def read_proof(self, token: str) -> ClerkProof | None:
        _assert_off_the_event_loop()
        self.asked.append(token)
        return self.proofs.get(token)

    def read_client(self, client_id: str) -> ClerkClient:
        _assert_off_the_event_loop()
        return ClerkClient(f"oa_{client_id}", client_id, "Claude")

    def end_approval(self, application_id: str, token: str) -> bool:
        _assert_off_the_event_loop()
        return False


def _assert_off_the_event_loop() -> None:
    with pytest.raises(RuntimeError):
        asyncio.get_running_loop()


@pytest.fixture(autouse=True)
def clerk(monkeypatch):
    fake = FakeClerk()
    monkeypatch.setattr(assistant_service, "read_proof", fake.read_proof)
    monkeypatch.setattr(assistant_service, "read_client", fake.read_client)
    monkeypatch.setattr(assistant_service, "end_approval", fake.end_approval)
    return fake


@pytest.fixture
def tools(monkeypatch):
    """The tools the server offers, which a test may add to before it opens `server`; what it
    adds is gone after it."""
    monkeypatch.setattr(assistants_server, "TOOLS", dict(TOOLS))
    return assistants_server.TOOLS


@pytest.fixture
def server(tools, clerk, client):
    """A client at the server's own host, of the app started again so that it offers `tools`."""
    with TestClient(app, base_url=ORIGIN) as server:
        yield server


def _post(server, method: str, token: str | None = None, params: dict | None = None, **headers):
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    return server.post(
        MCP_PATH,
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}},
        headers={"Accept": "application/json, text/event-stream", **headers},
    )


def _call(server, token: str, tool: str, **arguments) -> dict:
    """The result of one tool call, whether the tool answered or refused."""
    response = _post(server, "tools/call", token, {"name": tool, "arguments": arguments})
    assert response.status_code == 200, response.text
    return response.json()["result"]


def _answer(server, token: str, tool: str, **arguments):
    result = _call(server, token, tool, **arguments)
    assert not result.get("isError"), result
    if "structuredContent" not in result:
        # The library gives an answer that is one id as text alone.
        [content] = result["content"]
        return json.loads(content["text"])
    content = result["structuredContent"]
    return content["result"] if set(content) == {"result"} else content


def _refusal(server, token: str, tool: str, **arguments) -> dict:
    """The one JSON object the refusal's text ends in."""
    result = _call(server, token, tool, **arguments)
    assert result["isError"], result
    [content] = result["content"]
    return json.loads(content["text"].removeprefix(f"Error executing tool {tool}: "))


def _set_step(db, step: AssistantStep) -> None:
    db.exec(select(Assistant)).one().step = step
    db.commit()


def _connect(db, server, clerk, user, step: AssistantStep) -> str:
    """The proof of the one assistant connected, `user`'s, on `step`."""
    token = clerk.issue("oat_1", user)
    assert _post(server, "tools/list", token).status_code == 200
    _set_step(db, step)
    return token


def _make_deck(client, name: str, *cards: tuple[str, str]) -> dict:
    deck = client.post(
        "/api/decks",
        json={
            "name": name,
            "field_defs": [{"name": "Word", "type": "text"}, {"name": "Meaning", "type": "text"}],
        },
    )
    assert deck.status_code == 201, deck.text
    word, meaning = (field["id"] for field in deck.json()["field_defs"])
    for front, back in cards:
        card = client.post(
            "/api/cards",
            json={"deck_id": deck.json()["id"], "values": {word: front, meaning: back}},
        )
        assert card.status_code == 201, card.text
    return client.get(f"/api/decks/{deck.json()['id']}").json()


@pytest.fixture
def probe(tools):
    """Offers a tool `probe` on the first step, and returns the list of the callers it ran for."""
    ran: list[uuid.UUID] = []

    @assistant_tool(AssistantStep.read)
    def probe(db: Session, user_id: uuid.UUID) -> int:
        """Answers how many proofs are kept as it runs."""
        _assert_off_the_event_loop()
        ran.append(user_id)
        return db.exec(select(func.count()).select_from(AssistantToken)).one()

    return ran


class TestAProofRefused:
    def _issue(self, kind: str, db, clerk, user) -> str | None:
        match kind:
            case "none":
                return None
            case "without oat_":
                return "not-a-proof"
            case "not confirmed":
                return "oat_unknown"
            case "another address":
                return clerk.issue("oat_1", user, addresses=["https://other.example/mcp"])
            case "another spelling of the address":
                # The library takes this one for the server's own address.
                address = settings.assistants_url.replace("http", "HTTP", 1)
                return clerk.issue("oat_1", user, addresses=[address])
            case "no decks":
                return clerk.issue("oat_1", user, scopes=["offline_access"])
            case "no assistant":
                proof = clerk.proofs[clerk.issue("oat_1", user)]
                db.add(AssistantToken(user_id=user.id, client_id=proof.client_id, token="oat_0"))
                db.commit()
                return "oat_1"
        raise AssertionError(kind)

    @pytest.mark.parametrize(
        "kind, status",
        [
            ("none", 401),
            ("without oat_", 401),
            ("not confirmed", 401),
            ("another address", 401),
            ("another spelling of the address", 401),
            ("no assistant", 401),
            ("no decks", 403),
        ],
    )
    def test_reaches_no_tool_and_names_the_document_and_the_scope(
        self, db, clerk, existing_user, probe, server, kind, status
    ):
        token = self._issue(kind, db, clerk, existing_user)

        for method, params in (
            ("tools/call", {"name": "probe", "arguments": {}}),
            ("tools/list", {}),
            ("initialize", {}),
        ):
            response = _post(server, method, token, params)
            assert response.status_code == status, response.text
            header = response.headers["www-authenticate"]
            assert f'resource_metadata="{ORIGIN}{DOCUMENT_PATH}"' in header
            assert header.endswith(', scope="decks"')
        assert probe == []

    def test_one_without_oat_is_refused_by_the_real_check_with_no_request(
        self, monkeypatch, probe, server
    ):
        from app.clerk_oauth import read_proof

        def no_request(*args, **kwargs):
            raise AssertionError("a request was sent")

        monkeypatch.setattr("app.clerk_oauth.clerk_request", no_request)
        monkeypatch.setattr(assistant_service, "read_proof", read_proof)

        assert _post(server, "tools/list", "not-a-proof").status_code == 401

    @pytest.mark.parametrize("method", ["GET", "DELETE", "PUT"])
    def test_every_method_is_refused_without_a_proof(self, server, method):
        assert server.request(method, MCP_PATH).status_code == 401


class TestAProofAdmitted:
    def test_is_kept_before_the_tool_runs(self, clerk, existing_user, probe, server):
        token = clerk.issue("oat_1", existing_user)

        assert _answer(server, token, "probe") == 1
        assert probe == [existing_user.id]

    def test_clerk_is_asked_on_every_call(self, clerk, existing_user, probe, server):
        token = clerk.issue("oat_1", existing_user)
        _answer(server, token, "probe")
        _answer(server, token, "probe")
        assert clerk.asked == ["oat_1", "oat_1"]

        del clerk.proofs["oat_1"]
        assert _post(server, "tools/list", token).status_code == 401

    def test_each_call_runs_as_its_own_proofs_user(
        self, clerk, existing_user, other_user, probe, server
    ):
        mine, theirs = clerk.issue("oat_1", existing_user), clerk.issue("oat_2", other_user)

        for token in (mine, theirs, mine):
            _answer(server, token, "probe")

        assert probe == [existing_user.id, other_user.id, existing_user.id]


@pytest.mark.parametrize("host", ["evil.example", "localhost", "localhost:9999", "127.0.0.1:8000"])
def test_another_host_is_answered_421_and_reaches_no_tool(
    clerk, existing_user, probe, server, host
):
    token = clerk.issue("oat_1", existing_user)

    call = _post(server, "tools/call", token, {"name": "probe", "arguments": {}}, Host=host)

    assert call.status_code == 421
    assert server.get(DOCUMENT_PATH, headers={"Host": host}).status_code == 421
    assert probe == []


def test_the_document_names_the_server_the_issuer_and_the_scope(server):
    response = server.get(DOCUMENT_PATH)

    assert response.status_code == 200
    document = response.json()
    assert document["resource"] == settings.assistants_url
    assert document["authorization_servers"] == [settings.clerk_fapi_url]
    assert document["scopes_supported"] == ["decks"]


class TestReadingTools:
    def test_list_decks_gives_the_users_decks_most_recently_worked_on_first(
        self, client, act_as, clerk, existing_user, other_user, server
    ):
        act_as(other_user)
        _make_deck(client, "Theirs")
        act_as(existing_user)
        older = _make_deck(client, "Older", ("chat", "cat"), ("chien", "dog"))
        newer = _make_deck(client, "Newer")

        assert _answer(server, clerk.issue("oat_1", existing_user), "list_decks") == [
            {
                "id": deck["id"],
                "name": deck["name"],
                "card_count": count,
                "field_names": ["Word", "Meaning"],
            }
            for deck, count in ((newer, 0), (older, 2))
        ]

    def test_read_deck_gives_the_deck_whole(self, client, clerk, existing_user, server):
        deck = _make_deck(client, "Animals", ("chat", "cat"), ("chien", ""))

        answer = _answer(
            server, clerk.issue("oat_1", existing_user), "read_deck", deck_id=deck["id"]
        )

        assert answer == {
            "id": deck["id"],
            "name": "Animals",
            "fields": [
                {"id": field["id"], "name": field["name"], "type": "text"}
                for field in deck["field_defs"]
            ],
            "cards": [{"id": card["id"], "values": card["values"]} for card in deck["cards"]],
        }
        word, meaning = (field["id"] for field in deck["field_defs"])
        assert answer["cards"][0]["values"] == {word: "chien", meaning: ""}

    def test_a_value_the_database_lacks_reads_as_empty(
        self, db, client, clerk, existing_user, server
    ):
        deck = _make_deck(client, "Animals", ("chat", "cat"))
        [card] = deck["cards"]
        meaning = deck["field_defs"][1]["id"]
        db.delete(db.get(CardFieldValue, (uuid.UUID(card["id"]), uuid.UUID(meaning))))
        db.commit()

        answer = _answer(
            server, clerk.issue("oat_1", existing_user), "read_deck", deck_id=deck["id"]
        )

        assert answer["cards"][0]["values"][meaning] == ""

    def test_another_users_deck_reads_as_one_that_does_not_exist(
        self, client, act_as, clerk, existing_user, other_user, server
    ):
        act_as(other_user)
        theirs = _make_deck(client, "Theirs")["id"]
        token = clerk.issue("oat_1", existing_user)

        for deck_id in (theirs, str(uuid.uuid4())):
            assert _refusal(server, token, "read_deck", deck_id=deck_id) == {
                "message": "Deck not found",
                "id": deck_id,
            }

    def test_neither_writes_anything(self, client, clerk, existing_user, server):
        deck = _make_deck(client, "Animals", ("chat", "cat"))
        token = clerk.issue("oat_1", existing_user)

        _answer(server, token, "list_decks")
        _answer(server, token, "read_deck", deck_id=deck["id"])

        assert client.get(f"/api/decks/{deck['id']}").json() == deck


def test_every_tool_listed_is_registered_with_a_step_its_description_ends_with(
    clerk, existing_user, server
):
    response = _post(server, "tools/list", clerk.issue("oat_1", existing_user))

    listed = {tool["name"]: tool for tool in response.json()["result"]["tools"]}
    assert listed.keys() == TOOLS.keys()
    assert {"list_decks", "read_deck"} <= listed.keys()
    words = {"read": "Read", "make": "Make", "change": "Change", "delete": "Delete"}
    for name, tool in listed.items():
        step = TOOLS[name].step
        assert isinstance(step, AssistantStep)
        assert tool["description"].endswith(f'Needs the step "{words[step.value]}".')
        assert not {"db", "user_id"} & tool["inputSchema"]["properties"].keys()


class TestRefusals:
    @pytest.fixture
    def raising(self, tools):
        """Offers a tool `raises` on "Make" that raises what the returned function is given."""
        raised: list[Exception] = []
        ran: list[bool] = []

        @assistant_tool(AssistantStep.make)
        def raises(db: Session, user_id: uuid.UUID, count: int = 0) -> int:
            """Raises."""
            ran.append(True)
            raise raised[-1]

        raised.append(AssertionError("no error was given"))
        raises.ran = ran
        raises.error = raised.append
        return raises

    def test_a_step_too_low_names_both_steps_and_the_tool_does_not_run(
        self, db, clerk, existing_user, raising, server
    ):
        token = clerk.issue("oat_1", existing_user)
        assert _post(server, "tools/list", token).status_code == 200
        _set_step(db, AssistantStep.read)

        assert _refusal(server, token, "raises") == {
            "code": "step_too_low",
            "needed": "make",
            "held": "read",
        }
        assert raising.ran == []

    @pytest.mark.parametrize(
        "error, refusal",
        [
            (Refusal("a_code", "words"), {"code": "a_code", "message": "words"}),
            (ValueError("plain words"), {"message": "plain words"}),
            (
                ThingNotFound("Card", uuid.UUID(int=1)),
                {"message": "Card not found", "id": str(uuid.UUID(int=1))},
            ),
        ],
        ids=["refusal", "value_error", "thing_not_found"],
    )
    def test_each_refusal_ends_in_one_json_object(
        self, clerk, existing_user, raising, server, error, refusal
    ):
        raising.error(error)

        assert _refusal(server, clerk.issue("oat_1", existing_user), "raises") == refusal

    def test_arguments_that_do_not_fit_give_a_message_alone(
        self, clerk, existing_user, raising, server
    ):
        token = clerk.issue("oat_1", existing_user)

        for tool, arguments in (("read_deck", {"deck_id": "x"}), ("raises", {"count": "many"})):
            refusal = _refusal(server, token, tool, **arguments)
            assert refusal.keys() == {"message"}
            assert next(iter(arguments)) in refusal["message"]
        assert raising.ran == []

    def test_a_crash_tells_the_assistant_nothing(self, clerk, existing_user, raising, server):
        token = clerk.issue("oat_1", existing_user)
        with pytest.raises(ValueError) as invalid:
            DeckWhole.model_validate({})

        for error in (RuntimeError("secret"), LookupError("secret"), invalid.value):
            raising.error(error)
            result = _call(server, token, "raises")
            assert result["isError"]
            assert [c["text"] for c in result["content"]] == ["Error executing tool raises"]

    def test_an_assistant_gone_since_the_proof_check_is_a_crash_and_its_next_call_401(
        self, clerk, existing_user, monkeypatch, server
    ):
        token = clerk.issue("oat_1", existing_user)
        real = assistants_server.require_step

        def disconnect_then_require(db, caller, needed):
            with Session(engine) as other:
                other.delete(other.get(Assistant, caller.assistant_id))
                other.commit()
            real(db, caller, needed)

        monkeypatch.setattr(assistants_server, "require_step", disconnect_then_require)
        result = _call(server, token, "list_decks")

        assert [c["text"] for c in result["content"]] == ["Error executing tool list_decks"]
        assert _post(server, "tools/list", token).status_code == 401


class TestMakingTools:
    def _make(self, server, token: str, name: str = "Animals") -> tuple[str, str, str]:
        """The ids of a new deck and of its fields "Word" and "Meaning"."""
        deck = _answer(server, token, "make_deck", name=name, fields=["Word", "Meaning"])
        word, meaning = (field["id"] for field in deck["fields"])
        return deck["id"], word, meaning

    def test_a_deck_made_then_filled_is_read_back_whole_and_is_first(
        self, client, clerk, existing_user, server
    ):
        _make_deck(client, "Older")
        token = clerk.issue("oat_1", existing_user)

        deck = _answer(server, token, "make_deck", name="Animals", fields=["Word", "Meaning"])
        assert deck["name"] == "Animals"
        assert [(f["name"], f["type"]) for f in deck["fields"]] == [
            ("Word", "text"),
            ("Meaning", "text"),
        ]
        _make_deck(client, "Made since")
        word, meaning = (field["id"] for field in deck["fields"])
        cards = [{word: f"mot {n}", meaning: f"word {n}"} for n in range(4)] + [{word: "mot 4"}]
        ids = _answer(server, token, "make_cards", deck_id=deck["id"], cards=cards)

        whole = _answer(server, token, "read_deck", deck_id=deck["id"])
        assert {key: whole[key] for key in deck} == deck
        cards[4][meaning] = ""
        assert {card["id"]: card["values"] for card in whole["cards"]} == dict(
            zip(ids, cards, strict=True)
        )
        listed = _answer(server, token, "list_decks")
        assert [row["name"] for row in listed] == ["Animals", "Made since", "Older"]
        assert listed[0]["card_count"] == 5

    @pytest.mark.parametrize(
        "refused, message",
        [
            ({}, "card has no values"),
            ({str(uuid.UUID(int=1)): "x"}, "values references field id(s) not active"),
        ],
        ids=["no_value", "unknown_field"],
    )
    def test_one_card_refused_leaves_none_and_is_named_by_its_place(
        self, clerk, existing_user, server, refused, message
    ):
        token = clerk.issue("oat_1", existing_user)
        deck_id, word, _ = self._make(server, token)

        refusal = _refusal(
            server,
            token,
            "make_cards",
            deck_id=deck_id,
            cards=[{word: "chat"}, refused, {word: "chien"}],
        )

        assert refusal.keys() == {"message", "index"}
        assert refusal["index"] == 1
        assert refusal["message"].startswith(message)
        assert _answer(server, token, "read_deck", deck_id=deck_id)["cards"] == []

    def test_no_card_makes_nothing_and_leaves_the_deck_where_it_was(
        self, clerk, existing_user, server
    ):
        token = clerk.issue("oat_1", existing_user)
        older, _, _ = self._make(server, token, "Older")
        self._make(server, token, "Newer")

        assert _answer(server, token, "make_cards", deck_id=older, cards=[]) == []
        assert [d["name"] for d in _answer(server, token, "list_decks")] == ["Newer", "Older"]

    def test_a_deck_refused_says_why_and_makes_none(self, clerk, existing_user, server):
        token = clerk.issue("oat_1", existing_user)
        self._make(server, token, "Taken")

        blank = _refusal(server, token, "make_deck", name=" ", fields=["Word", "Meaning"])
        taken = _refusal(server, token, "make_deck", name="Taken", fields=["Word", "Meaning"])
        one_field = _refusal(server, token, "make_deck", name="Short", fields=["Word"])

        assert blank == {"message": "name must not be empty"}
        assert taken["code"] == "deck_name_taken"
        assert one_field["code"] == "too_few_fields"
        assert [d["name"] for d in _answer(server, token, "list_decks")] == ["Taken"]

    def test_another_users_deck_takes_no_card(
        self, client, act_as, clerk, existing_user, other_user, server
    ):
        act_as(other_user)
        theirs = _make_deck(client, "Theirs")
        word = theirs["field_defs"][0]["id"]

        assert _refusal(
            server,
            clerk.issue("oat_1", existing_user),
            "make_cards",
            deck_id=theirs["id"],
            cards=[{word: "chat"}],
        ) == {"message": "Deck not found", "id": theirs["id"]}
        assert client.get(f"/api/decks/{theirs['id']}").json() == theirs

    def test_an_assistant_on_read_makes_nothing(self, db, clerk, existing_user, server):
        token = clerk.issue("oat_1", existing_user)
        deck_id, word, _ = self._make(server, token)
        _set_step(db, AssistantStep.read)
        too_low = {"code": "step_too_low", "needed": "make", "held": "read"}

        cards = [{word: "chat"}]
        assert _refusal(server, token, "make_cards", deck_id=deck_id, cards=cards) == too_low
        fields = ["Word", "Meaning"]
        assert _refusal(server, token, "make_deck", name="Other", fields=fields) == too_low
        [deck] = _answer(server, token, "list_decks")
        assert (deck["id"], deck["card_count"]) == (deck_id, 0)


class TestChangingTools:
    @pytest.fixture
    def token(self, db, server, clerk, existing_user) -> str:
        return _connect(db, server, clerk, existing_user, AssistantStep.change)

    @pytest.fixture
    def deck(self, client) -> dict:
        return _make_deck(client, "Animals", ("chat", "cat"), ("chien", "dog"))

    @pytest.fixture
    def theirs(self, client, act_as, existing_user, other_user) -> dict:
        act_as(other_user)
        deck = _make_deck(client, "Theirs", ("loup", "wolf"))
        act_as(existing_user)
        return deck

    def _read(self, client, deck: dict) -> dict:
        return client.get(f"/api/decks/{deck['id']}").json()

    def test_an_assistant_on_make_changes_nothing(
        self, db, client, clerk, existing_user, server, deck
    ):
        token = _connect(db, server, clerk, existing_user, AssistantStep.make)
        word = deck["field_defs"][0]["id"]
        too_low = {"code": "step_too_low", "needed": "change", "held": "make"}

        assert _refusal(server, token, "change_deck", deck_id=deck["id"], name="Other") == too_low
        changes = [{"id": deck["cards"][0]["id"], "values": {word: "x"}}]
        assert _refusal(server, token, "change_cards", changes=changes) == too_low
        assert self._read(client, deck) == deck

    def test_a_deck_is_renamed_and_its_fields_added_renamed_and_put_in_order(
        self, db, client, server, token, deck
    ):
        _make_deck(client, "Made since")
        word, meaning = (field["id"] for field in deck["field_defs"])

        changed = _answer(
            server,
            token,
            "change_deck",
            deck_id=deck["id"],
            name=" Beasts ",
            add_fields=[" Plural", "Note"],
            rename_fields=[{"id": meaning, "name": " English "}],
            field_order=["Plural ", meaning.upper(), word, " Note"],
        )

        assert (changed["id"], changed["name"]) == (deck["id"], "Beasts")
        assert [(f["name"], f["type"]) for f in changed["fields"]] == [
            (name, "text") for name in ("Plural", "English", "Word", "Note")
        ]
        plural, english, unchanged, note = (field["id"] for field in changed["fields"])
        assert (english, unchanged) == (meaning, word)
        rows = db.exec(
            select(CardFieldValue).where(
                CardFieldValue.field_def_id.in_([uuid.UUID(plural), uuid.UUID(note)])
            )
        ).all()
        assert sorted((str(row.card_id), str(row.field_def_id), row.value) for row in rows) == (
            sorted((card["id"], field, "") for card in deck["cards"] for field in (plural, note))
        )
        listed = _answer(server, token, "list_decks")
        assert [row["name"] for row in listed] == ["Beasts", "Made since"]

    def test_what_is_left_out_of_a_deck_stays(self, client, server, token, deck):
        fields = [
            {"id": field["id"], "name": field["name"], "type": "text"}
            for field in deck["field_defs"]
        ]

        assert _answer(server, token, "change_deck", deck_id=deck["id"]) == {
            "id": deck["id"],
            "name": "Animals",
            "fields": fields,
        }
        assert self._read(client, deck) == deck

        added = _answer(server, token, "change_deck", deck_id=deck["id"], add_fields=["Note"])
        assert added["name"] == "Animals"
        assert added["fields"][:2] == fields
        assert [field["name"] for field in added["fields"][2:]] == ["Note"]

    def _refused_deck(self, server, token, deck, **arguments) -> dict:
        """The refusal of a change of the deck that would also rename it and, unless `arguments`
        name others, add the field "Plural"."""
        arguments = {"name": "Other", "add_fields": ["Plural"], **arguments}
        return _refusal(server, token, "change_deck", deck_id=deck["id"], **arguments)

    def test_a_name_taken_is_refused_by_its_code(self, client, server, token, deck):
        other = _make_deck(client, "Taken")
        word = deck["field_defs"][0]["id"]

        two_added = self._refused_deck(server, token, deck, add_fields=["Note", " Note "])
        assert two_added == {
            "code": "field_name_taken",
            "message": "two added fields have one name",
        }
        for arguments, code in (
            ({"name": "Taken"}, "deck_name_taken"),
            ({"add_fields": ["Meaning"]}, "field_name_taken"),
            ({"rename_fields": [{"id": word, "name": "Meaning"}]}, "field_name_taken"),
        ):
            assert self._refused_deck(server, token, deck, **arguments)["code"] == code
        assert self._read(client, deck) == deck
        assert self._read(client, other) == other

    def test_an_order_or_a_blank_name_refused_says_why_and_writes_nothing(
        self, client, server, token, deck
    ):
        word, meaning = (field["id"] for field in deck["field_defs"])
        unfit = "order must hold each of the deck's fields once, the added ones included"
        stray = 'order names "{}", which is neither a field\'s id nor a field this call adds'
        blank = "a field's name must not be blank"

        for arguments, message in (
            ({"field_order": [word, "Plural"]}, unfit),
            ({"field_order": [word, meaning]}, unfit),
            ({"field_order": [word, meaning, "Plural", word]}, unfit),
            ({"field_order": [word, word, "Plural"]}, unfit),
            ({"field_order": []}, unfit),
            ({"field_order": [word, "Meaning", "Plural"]}, stray.format("Meaning")),
            ({"add_fields": [" "]}, blank),
            ({"rename_fields": [{"id": word, "name": ""}]}, blank),
            ({"name": " "}, "name must not be empty"),
        ):
            assert self._refused_deck(server, token, deck, **arguments) == {"message": message}
        assert self._read(client, deck) == deck

    def test_a_field_of_another_deck_is_not_found(self, client, server, token, deck):
        other = _make_deck(client, "Other")
        word, meaning = (field["id"] for field in deck["field_defs"])
        stray = other["field_defs"][0]["id"]

        for arguments in (
            {"rename_fields": [{"id": stray, "name": "Mot"}]},
            {"field_order": [word, meaning, stray, "Plural"]},
        ):
            assert self._refused_deck(server, token, deck, **arguments) == {
                "message": "Field not found",
                "id": stray,
            }
        assert self._read(client, deck) == deck
        assert self._read(client, other) == other

    def test_cards_of_several_decks_change_and_come_back_whole_in_the_order_given(
        self, client, server, token, deck
    ):
        verbs = _make_deck(client, "Verbs", ("aller", "to go"))
        _make_deck(client, "Made since")
        word, meaning = (field["id"] for field in deck["field_defs"])
        verb, _ = (field["id"] for field in verbs["field_defs"])
        [go] = verbs["cards"]
        # The deck lists the card made last first.
        dog, cat = deck["cards"]

        changed = _answer(
            server,
            token,
            "change_cards",
            changes=[
                {"id": cat["id"], "values": {word: "chatte", meaning: ""}},
                {"id": go["id"], "values": {verb: "s'en aller"}},
            ],
        )

        assert changed == [
            {"id": cat["id"], "values": {word: "chatte", meaning: ""}},
            {"id": go["id"], "values": go["values"] | {verb: "s'en aller"}},
        ]
        whole = _answer(server, token, "read_deck", deck_id=deck["id"])
        assert whole["cards"] == [changed[0], {"id": dog["id"], "values": dog["values"]}]
        names = [row["name"] for row in _answer(server, token, "list_decks")]
        assert (set(names[:2]), names[2]) == ({"Animals", "Verbs"}, "Made since")

    def test_one_card_refused_leaves_every_card_and_is_named_by_its_place(
        self, client, server, token, deck
    ):
        word, meaning = (field["id"] for field in deck["field_defs"])
        first, second = (card["id"] for card in deck["cards"])

        for refused, message in (
            ({"id": second, "values": {word: "", meaning: " "}}, "card has no values"),
            ({"id": first, "values": {meaning: "x"}}, "card is named twice"),
            (
                {"id": second, "values": {str(uuid.UUID(int=1)): "x"}},
                "values references field id(s) not active on this deck: "
                f"['{uuid.UUID(int=1)}']",
            ),
        ):
            changes = [{"id": first, "values": {word: "x"}}, refused]
            assert _refusal(server, token, "change_cards", changes=changes) == {
                "message": message,
                "index": 1,
            }
        assert self._read(client, deck) == deck

    def test_another_users_deck_and_card_are_not_found(
        self, client, act_as, other_user, server, token, deck, theirs
    ):
        word, their_word = (d["field_defs"][0]["id"] for d in (deck, theirs))
        [their_card] = theirs["cards"]

        assert _refusal(server, token, "change_deck", deck_id=theirs["id"], name="Mine") == {
            "message": "Deck not found",
            "id": theirs["id"],
        }
        changes = [
            {"id": deck["cards"][0]["id"], "values": {word: "x"}},
            {"id": their_card["id"], "values": {their_word: "x"}},
        ]
        assert _refusal(server, token, "change_cards", changes=changes) == {
            "message": "Card not found",
            "id": their_card["id"],
        }
        assert self._read(client, deck) == deck
        act_as(other_user)
        assert self._read(client, theirs) == theirs

    def test_neither_offers_a_delete_and_both_say_which_step_does(self, server, token):
        listed = _post(server, "tools/list", token).json()["result"]["tools"]
        tools = {tool["name"]: tool for tool in listed}

        for name, offered in (
            ("change_deck", {"deck_id", "name", "add_fields", "rename_fields", "field_order"}),
            ("change_cards", {"changes"}),
        ):
            assert tools[name]["inputSchema"]["properties"].keys() == offered
            assert 'that needs the step "Delete"' in " ".join(tools[name]["description"].split())


class TestDeletingTools:
    @pytest.fixture
    def token(self, db, server, clerk, existing_user) -> str:
        return _connect(db, server, clerk, existing_user, AssistantStep.delete)

    @pytest.fixture
    def deck(self, client) -> dict:
        """A deck of fields "Word", "Meaning" and "Note" and two cards."""
        deck = _make_deck(client, "Animals", ("chat", "cat"), ("chien", "dog"))
        return self._add_note(client, deck)

    @pytest.fixture
    def theirs(self, client, act_as, existing_user, other_user) -> dict:
        act_as(other_user)
        deck = self._add_note(client, _make_deck(client, "Theirs", ("loup", "wolf")))
        act_as(existing_user)
        return deck

    def _add_note(self, client, deck: dict) -> dict:
        added = client.post(
            f"/api/decks/{deck['id']}/fields", json={"name": "Note", "type": "text"}
        )
        assert added.status_code == 201, added.text
        return self._read(client, deck)

    def _read(self, client, deck: dict) -> dict:
        return client.get(f"/api/decks/{deck['id']}").json()

    def test_an_assistant_on_change_deletes_nothing(
        self, db, client, clerk, existing_user, server, deck
    ):
        token = _connect(db, server, clerk, existing_user, AssistantStep.change)

        for tool, arguments in (
            ("delete_cards", {"card_ids": [deck["cards"][0]["id"]]}),
            ("delete_fields", {"field_ids": [deck["field_defs"][2]["id"]]}),
            ("delete_deck", {"deck_id": deck["id"]}),
        ):
            assert _refusal(server, token, tool, **arguments) == {
                "code": "step_too_low",
                "needed": "delete",
                "held": "change",
            }
        assert self._read(client, deck) == deck

    def test_cards_of_several_decks_go_and_their_decks_come_first(
        self, client, server, token, deck
    ):
        verbs = _make_deck(client, "Verbs", ("aller", "to go"))
        _make_deck(client, "Made since")
        gone, kept = (card["id"] for card in deck["cards"])
        ids = [verbs["cards"][0]["id"], gone]

        assert _answer(server, token, "delete_cards", card_ids=ids) == ids

        assert [card["id"] for card in self._read(client, deck)["cards"]] == [kept]
        assert self._read(client, verbs)["cards"] == []
        names = [row["name"] for row in _answer(server, token, "list_decks")]
        assert (set(names[:2]), names[2]) == ({"Animals", "Verbs"}, "Made since")

    def test_fields_of_several_decks_go_from_every_card_and_their_decks_come_first(
        self, client, server, token, deck
    ):
        verbs = self._add_note(client, _make_deck(client, "Verbs", ("aller", "to go")))
        _make_deck(client, "Made since")
        word, meaning, note = (field["id"] for field in deck["field_defs"])
        ids = [word, verbs["field_defs"][2]["id"]]

        assert _answer(server, token, "delete_fields", field_ids=ids) == ids

        after = self._read(client, deck)
        assert [field["id"] for field in after["field_defs"]] == [meaning, note]
        assert [card["values"].keys() for card in after["cards"]] == [{meaning, note}] * 2
        assert [f["name"] for f in self._read(client, verbs)["field_defs"]] == ["Word", "Meaning"]
        names = [row["name"] for row in _answer(server, token, "list_decks")]
        assert (set(names[:2]), names[2]) == ({"Animals", "Verbs"}, "Made since")

    def test_a_deck_goes_and_leaves_the_practices_that_held_it(
        self, client, server, token, deck
    ):
        verbs = _make_deck(client, "Verbs", ("aller", "to go"))
        practice = create_practice(client, {deck["id"]: None, verbs["id"]: None}, "Both")

        assert _answer(server, token, "delete_deck", deck_id=deck["id"]) == deck["id"]

        assert [row["name"] for row in _answer(server, token, "list_decks")] == ["Verbs"]
        left = client.get(f"/api/practices/{practice['id']}")
        assert left.status_code == 200, left.text
        assert verbs["id"] in left.text
        assert deck["id"] not in left.text

    def test_another_users_things_are_not_found_and_nothing_goes(
        self, client, act_as, other_user, server, token, deck, theirs
    ):
        their_card, their_field = theirs["cards"][0]["id"], theirs["field_defs"][2]["id"]
        my_card, my_field = deck["cards"][0]["id"], deck["field_defs"][2]["id"]

        for tool, arguments, thing, id in (
            ("delete_cards", {"card_ids": [my_card, their_card]}, "Card", their_card),
            ("delete_fields", {"field_ids": [my_field, their_field]}, "Field", their_field),
            ("delete_deck", {"deck_id": theirs["id"]}, "Deck", theirs["id"]),
        ):
            refusal = _refusal(server, token, tool, **arguments)
            assert refusal == {"message": f"{thing} not found", "id": id}
        assert self._read(client, deck) == deck
        act_as(other_user)
        assert self._read(client, theirs) == theirs

    def test_a_deck_left_with_one_field_keeps_them_all(self, client, server, token, deck):
        verbs = self._add_note(client, _make_deck(client, "Verbs", ("aller", "to go")))
        _, meaning, note = (field["id"] for field in deck["field_defs"])
        spare = verbs["field_defs"][2]["id"]

        for ids in ([meaning, note], [spare, meaning, note]):
            refusal = _refusal(server, token, "delete_fields", field_ids=ids)
            assert refusal["code"] == "too_few_fields"
        assert self._read(client, deck) == deck
        assert self._read(client, verbs) == verbs

    def test_one_thing_named_twice_goes_once(self, client, server, token, deck):
        card, note = deck["cards"][0]["id"], deck["field_defs"][2]["id"]

        assert _answer(server, token, "delete_cards", card_ids=[card, card]) == [card, card]
        assert _answer(server, token, "delete_fields", field_ids=[note, note]) == [note, note]

        after = self._read(client, deck)
        assert (len(after["cards"]), len(after["field_defs"])) == (1, 2)

    def test_each_says_what_goes_for_good_and_takes_ids_alone(self, server, token):
        listed = _post(server, "tools/list", token).json()["result"]["tools"]
        tools = {tool["name"]: tool for tool in listed}

        for name, offered, words in (
            ("delete_cards", "card_ids", []),
            ("delete_fields", "field_ids", ["its value on every card"]),
            ("delete_deck", "deck_id", ["with its cards", "taken out of every practice"]),
        ):
            assert tools[name]["inputSchema"]["properties"].keys() == {offered}
            description = " ".join(tools[name]["description"].split())
            for said in ("gone for good", "the user's mastery of", *words):
                assert said in description


@contextlib.asynccontextmanager
async def _protocols_own_client(token: str):
    """The protocol's own client, connected with the proof to the server in this process, and the
    HTTP client it calls through, which reaches the app's routes too."""
    http = httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=app), headers={"Authorization": f"Bearer {token}"}
    )
    async with (
        assistants_server.assistants_lifespan(app),
        http,
        Client(streamable_http_client(settings.assistants_url, http_client=http)) as assistant,
    ):
        yield assistant, http


async def _use(assistant: Client, tool: str, **arguments):
    """What the tool answers the protocol's own client."""
    result = await assistant.call_tool(tool, arguments)
    assert not result.is_error, result.content
    return result.structured_content


def test_the_protocols_own_client_makes_a_deck_and_reads_it_back(client, clerk, existing_user):
    token = clerk.issue("oat_1", existing_user)
    cards_made = [
        ("chat", "cat"),
        ("chien", "dog"),
        ("loup", "wolf"),
        ("ours", "bear"),
        ("âne", ""),
    ]

    async def use_the_server() -> dict:
        async with _protocols_own_client(token) as (assistant, _):
            listed = await assistant.list_tools()
            assert sorted(tool.name for tool in listed.tools) == [
                "change_cards",
                "change_deck",
                "delete_cards",
                "delete_deck",
                "delete_fields",
                "list_decks",
                "make_cards",
                "make_deck",
                "read_deck",
            ]

            deck = await _use(assistant, "make_deck", name="Animals", fields=["Word", "Meaning"])
            word, meaning = (field["id"] for field in deck["fields"])
            cards = [{word: front, meaning: back} for front, back in cards_made]
            await _use(assistant, "make_cards", deck_id=deck["id"], cards=cards)
            return await _use(assistant, "read_deck", deck_id=deck["id"])

    _make_deck(client, "Older")
    whole = asyncio.run(use_the_server())

    word, meaning = (field["id"] for field in whole["fields"])
    assert {(c["values"][word], c["values"][meaning]) for c in whole["cards"]} == set(cards_made)
    first, _ = client.get("/api/decks").json()
    assert (first["id"], first["name"], first["card_count"]) == (whole["id"], "Animals", 5)


def test_the_protocols_own_client_goes_as_far_as_its_user_lets_it(client, clerk, existing_user):
    token = clerk.issue("oat_1", existing_user)
    animals = _make_deck(client, "Animals", ("chat", "cat"), ("chien", "dog"))
    verbs = _make_deck(client, "Verbs", ("aller", "to go"))
    dog, cat = (card["id"] for card in animals["cards"])
    word = animals["field_defs"][0]["id"]

    async def use_the_server() -> None:
        async with _protocols_own_client(token) as (assistant, http):

            async def refused(tool: str, **arguments) -> dict:
                result = await assistant.call_tool(tool, arguments)
                assert result.is_error, result.structured_content
                [content] = result.content
                return json.loads(content.text.removeprefix(f"Error executing tool {tool}: "))

            async def let_go_as_far_as(step: str) -> None:
                routes = f"{ORIGIN}/api/assistants"
                [connected] = (await http.get(routes)).json()["assistants"]
                moved = await http.patch(f"{routes}/{connected['id']}", json={"step": step})
                assert moved.status_code == 204, moved.text

            changes = [{"id": cat, "values": {word: "chatte"}}]
            assert await refused("change_cards", changes=changes) == {
                "code": "step_too_low",
                "needed": "change",
                "held": "make",
            }

            await let_go_as_far_as("change")
            [changed] = (await _use(assistant, "change_cards", changes=changes))["result"]
            assert changed["values"][word] == "chatte"
            deck = await _use(
                assistant, "change_deck", deck_id=animals["id"], add_fields=["Note"]
            )
            assert await refused("delete_cards", card_ids=[dog]) == {
                "code": "step_too_low",
                "needed": "delete",
                "held": "change",
            }

            await let_go_as_far_as("delete")
            await _use(assistant, "delete_cards", card_ids=[dog])
            await _use(assistant, "delete_fields", field_ids=[deck["fields"][1]["id"]])
            await _use(assistant, "delete_deck", deck_id=verbs["id"])

    asyncio.run(use_the_server())

    [left] = client.get("/api/decks").json()
    assert (left["id"], left["card_count"], left["field_names"]) == (
        animals["id"],
        1,
        ["Word", "Note"],
    )
    [card] = client.get(f"/api/decks/{animals['id']}").json()["cards"]
    assert (card["id"], card["values"][word]) == (cat, "chatte")


def test_the_app_started_twice_answers_each_time(client, clerk, existing_user):
    token = clerk.issue("oat_1", existing_user)

    for _ in range(2):
        with TestClient(app, base_url=ORIGIN) as server:
            assert _answer(server, token, "list_decks") == []


def test_starting_the_app_leaves_the_processs_logging_as_it_was(client, monkeypatch):
    root_logger = logging.getLogger()
    # The library adds its handler only where there is none, and pytest has its own there.
    monkeypatch.setattr(root_logger, "handlers", [])
    level = root_logger.level

    with TestClient(app, base_url=ORIGIN):
        assert root_logger.handlers == []
        assert root_logger.level == level


def test_no_token_is_logged(clerk, existing_user, server, caplog):
    caplog.set_level("DEBUG")
    _answer(server, clerk.issue("oat_secret", existing_user), "list_decks")
    _post(server, "tools/list", clerk.issue("oat_secret", existing_user, addresses=["https://x/"]))
    _call(server, clerk.issue("oat_secret", existing_user), "read_deck", deck_id=str(uuid.uuid4()))

    assert "oat_secret" not in caplog.text
