import httpx
import pytest

from app.clerk_oauth import (
    ClerkClient,
    ClerkProof,
    clerk_request,
    end_approval,
    read_client,
    read_proof,
)
from app.clerk_users import CLERK_API_URL, CLERK_TIMEOUT_SECONDS, ClerkUnavailable
from app.config import settings

GOOD_ANSWER = {
    "object": "clerk_idp_oauth_access_token",
    "client_id": "client_abc",
    "subject": "user_abc",
    "scopes": ["decks", "offline_access"],
    "aud": ["http://localhost:8000/mcp"],
    "revoked": False,
    "expired": False,
}

NO_ANSWER = [httpx.ReadTimeout("timed out"), httpx.ConnectError("connection refused")]
NO_ANSWER_IDS = ["timeout", "refused_connection"]


@pytest.fixture
def clerk(monkeypatch):
    """Replaces `httpx.request`. `clerk(answer)` sets what every request gets, a response to
    return or an error to raise, and returns the list the requests are recorded in."""
    sent: list[dict] = []

    def set_answer(answer: httpx.Response | Exception) -> list[dict]:
        def fake_request(method: str, url: str, **kwargs) -> httpx.Response:
            sent.append({"method": method, "url": url, **kwargs})
            if isinstance(answer, Exception):
                raise answer
            return answer

        monkeypatch.setattr(httpx, "request", fake_request)
        return sent

    return set_answer


def _request(method: str, path: str, *, json: dict | None = None, params: dict | None = None):
    return {
        "method": method,
        "url": f"{CLERK_API_URL}{path}",
        "headers": {"Authorization": f"Bearer {settings.clerk_secret_key}"},
        "json": json,
        "params": params,
        "timeout": CLERK_TIMEOUT_SECONDS,
    }


class TestClerkRequest:
    def test_sends_the_request_with_the_key_and_the_timeout(self, clerk):
        sent = clerk(httpx.Response(418))

        response = clerk_request("DELETE", "/things/1", json={"a": 1}, params={"b": "2"})

        assert response.status_code == 418
        assert sent == [_request("DELETE", "/things/1", json={"a": 1}, params={"b": "2"})]

    @pytest.mark.parametrize("error", NO_ANSWER, ids=NO_ANSWER_IDS)
    def test_no_answer_raises_naming_the_error(self, clerk, error):
        clerk(error)

        with pytest.raises(ClerkUnavailable, match=type(error).__name__):
            clerk_request("GET", "/things")


class TestReadProof:
    def test_asks_clerk_and_returns_what_it_says(self, clerk):
        sent = clerk(httpx.Response(200, json=GOOD_ANSWER))

        assert read_proof("oat_abc") == ClerkProof(
            token="oat_abc",
            client_id="client_abc",
            clerk_user_id="user_abc",
            scopes=frozenset({"decks", "offline_access"}),
            addresses=frozenset({"http://localhost:8000/mcp"}),
        )
        assert sent == [
            _request(
                "POST",
                "/oauth_applications/access_tokens/verify",
                json={"access_token": "oat_abc"},
            )
        ]

    def test_an_answer_without_aud_holds_no_address(self, clerk):
        clerk(httpx.Response(200, json={k: v for k, v in GOOD_ANSWER.items() if k != "aud"}))

        assert read_proof("oat_abc").addresses == frozenset()

    @pytest.mark.parametrize("token", ["", "abc", "eyJhbGciOiJSUzI1NiJ9.e30.abc", "xoat_abc"])
    def test_a_token_in_another_format_is_refused_with_no_request(self, clerk, token):
        sent = clerk(httpx.Response(200, json=GOOD_ANSWER))

        assert read_proof(token) is None
        assert sent == []

    @pytest.mark.parametrize(
        "answer",
        [
            httpx.Response(404),
            httpx.Response(500),
            *NO_ANSWER,
            httpx.Response(200, json=GOOD_ANSWER | {"revoked": True}),
            httpx.Response(200, json=GOOD_ANSWER | {"expired": True}),
        ],
        ids=["404", "500", *NO_ANSWER_IDS, "revoked", "expired"],
    )
    def test_a_proof_clerk_does_not_confirm_is_none(self, clerk, answer):
        clerk(answer)

        assert read_proof("oat_abc") is None


class TestReadClient:
    def test_takes_the_entry_with_the_client_id_and_not_the_first(self, clerk):
        sent = clerk(
            httpx.Response(
                200,
                json={
                    "data": [
                        {"id": "oa_1", "client_id": "client_other", "name": "client_abc"},
                        {"id": "oa_2", "client_id": "client_abc", "name": "Claude Code"},
                    ]
                },
            )
        )

        assert read_client("client_abc") == ClerkClient(
            application_id="oa_2", client_id="client_abc", name="Claude Code"
        )
        assert sent == [_request("GET", "/oauth_applications", params={"name_query": "client_abc"})]

    def test_a_client_known_by_a_hosted_file_is_asked_for_as_one(self, clerk):
        client_id = "https://claude.ai/oauth/claude-code-client-metadata"
        sent = clerk(
            httpx.Response(
                200, json={"data": [{"id": "oa_1", "client_id": client_id, "name": "Claude Code"}]}
            )
        )

        assert read_client(client_id) == ClerkClient(
            application_id="oa_1", client_id=client_id, name="Claude Code"
        )
        assert sent == [
            _request(
                "GET",
                "/oauth_applications",
                params={"name_query": client_id, "client_id_metadata_document": "true"},
            )
        ]

    def test_no_entry_with_the_client_id_raises(self, clerk):
        entry = {"id": "oa_1", "client_id": "client_other", "name": "client_abc"}
        clerk(httpx.Response(200, json={"data": [entry]}))

        with pytest.raises(ClerkUnavailable):
            read_client("client_abc")

    @pytest.mark.parametrize(
        "answer",
        [httpx.Response(404), httpx.Response(500), *NO_ANSWER],
        ids=["404", "500", *NO_ANSWER_IDS],
    )
    def test_any_answer_but_success_raises(self, clerk, answer):
        clerk(answer)

        with pytest.raises(ClerkUnavailable):
            read_client("client_abc")


class TestEndApproval:
    def test_hands_the_proof_back(self, clerk):
        sent = clerk(httpx.Response(200))

        assert end_approval("oa_1", "oat_abc") is True
        assert sent == [
            _request("POST", "/oauth_applications/oa_1/revoke_token", json={"token": "oat_abc"})
        ]

    @pytest.mark.parametrize(
        "answer",
        [httpx.Response(404), httpx.Response(500), *NO_ANSWER],
        ids=["404", "500", *NO_ANSWER_IDS],
    )
    def test_any_other_answer_is_false(self, clerk, answer):
        clerk(answer)

        assert end_approval("oa_1", "oat_abc") is False
