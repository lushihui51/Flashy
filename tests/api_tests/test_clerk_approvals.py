import io
import json
import os
import re
import secrets
import stat
import time
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from app.clerk_users import CLERK_API_URL
from app.config import settings
from app.scripts.clerk_approvals import OCCASIONS, REDIRECT_ADDRESS, main

INSTANCE = settings.clerk_fapi_url.rstrip("/")
REAL_INPUT = input


class FakeClerk:
    """A Clerk that does everything Flashy relies on, in place of `httpx.request`, with the
    browser of a developer who does what the script asks, in place of `input`.

    `requests` holds each request as "<METHOD> <url>"; `clients` the ones registered and not
    deleted, by application id. A flag set to False is one thing Clerk stops doing."""

    def __init__(self, capsys):
        self.capsys = capsys
        self.output = ""
        self.requests: list[str] = []
        self.clients: dict[str, dict] = {}
        self.registered = 0
        self.users = {"user_dev", "user_new"}
        self.codes: dict[str, dict] = {}
        self.approvals: list[dict] = []
        self.refresh_ends_the_previous = True
        self.refuses_email = True

    # Clerk

    def request(self, method, url, *, json=None, data=None, params=None, headers=None, timeout):
        self.requests.append(f"{method} {url}")
        if url.startswith(CLERK_API_URL):
            assert headers == {"Authorization": f"Bearer {settings.clerk_secret_key}"}
            status, body = self._server_api(method, url.removeprefix(CLERK_API_URL), json, params)
        else:
            assert headers is None
            status, body = self._instance(url.removeprefix(INSTANCE), json, data)
        return httpx.Response(status, json=body, request=httpx.Request(method, url))

    def _instance(self, path, json, data):
        if path == "/.well-known/oauth-authorization-server":
            return 200, {
                "authorization_endpoint": f"{INSTANCE}/oauth/authorize",
                "token_endpoint": f"{INSTANCE}/oauth/token",
                "registration_endpoint": f"{INSTANCE}/oauth/register",
                "client_id_metadata_document_supported": True,
            }
        if path == "/oauth/register":
            self.registered += 1
            client_id = f"client_{self.registered}"
            self.clients[f"oa_{self.registered}"] = {
                "id": f"oa_{self.registered}",
                "client_id": client_id,
                "name": json["client_name"],
            }
            return 201, {"client_id": client_id}
        assert path == "/oauth/token"
        assert data["resource"] == settings.assistants_url
        if data["grant_type"] == "authorization_code":
            approval = self.codes.pop(data["code"])
            self.approvals.append(approval)
        else:
            approval = next(
                (a for a in self.approvals if a["refresh_token"] == data["refresh_token"]), None
            )
            if approval is None or approval["ended"]:
                return 400, {"error": "invalid_grant"}
            if self.refresh_ends_the_previous:
                approval["good"].clear()
        proof = f"oat_{secrets.token_hex(8)}"
        approval["issued"].add(proof)
        approval["good"].add(proof)
        return 200, {"access_token": proof, "refresh_token": approval["refresh_token"]}

    def _server_api(self, method, path, json, params):
        if path == "/oauth_applications/access_tokens/verify":
            for approval in self.approvals:
                if json["access_token"] in approval["good"] and not approval["ended"]:
                    return 200, {
                        "client_id": approval["client_id"],
                        "subject": approval["user"],
                        "scopes": approval["scopes"],
                        "aud": [settings.assistants_url],
                        "revoked": False,
                        "expired": False,
                    }
            return 404, {"errors": []}
        if path == "/oauth_applications":
            query = params["name_query"]
            found = [c for c in self.clients.values() if query in (c["client_id"], c["name"])]
            return 200, {"data": found}
        if path.endswith("/revoke_token"):
            for approval in self.approvals:
                if json["token"] in approval["issued"]:
                    approval["ended"] = True
                    return 200, {}
            return 404, {"errors": []}
        if method == "DELETE" and path.startswith("/oauth_applications/"):
            found = self.clients.pop(path.removeprefix("/oauth_applications/"), None)
            return (200 if found else 404), {}
        user_id = path.removeprefix("/users/")
        assert user_id in self.users
        if method == "DELETE":
            self.users.remove(user_id)
            for approval in self.approvals:
                approval["ended"] = approval["ended"] or approval["user"] == user_id
            return 200, {}
        return 200, {"email_addresses": [{"email_address": "new@example.com"}]}

    # The developer

    def input(self, prompt=""):
        self.output += self.capsys.readouterr().out
        if "ended at" in prompt:
            return self._open(re.findall(r"Open: (\S+)", self.output)[-1])
        if "Did a window" in prompt:
            email_asked = "email" in re.findall(r"Open: (\S+)", self.output)[-1]
            return "n" if email_asked and self.refuses_email else "y"
        assert "to delete this user" in prompt
        return "user_new"

    def _open(self, address):
        asked = {name: values[0] for name, values in parse_qs(urlsplit(address).query).items()}
        assert asked["resource"] == settings.assistants_url
        assert asked["code_challenge_method"] == "S256"
        ended_at = f"{REDIRECT_ADDRESS}?state={asked['state']}"
        if "email" in asked.get("scope", "") and self.refuses_email:
            return f"{ended_at}&error=invalid_scope"
        # What the script last told the developer to do decides how they approve.
        told = self.output.rsplit("\n   Open: ", 1)[0].rsplit("\n", 1)[-1]
        code = secrets.token_hex(8)
        self.codes[code] = {
            "client_id": asked["client_id"],
            "user": "user_new" if "sign up" in told else "user_dev",
            "scopes": ["offline_access"] if "Untick" in told else ["decks", "offline_access"],
            "refresh_token": f"refresh-{code}",
            "issued": set(),
            "good": set(),
            "ended": False,
        }
        return f"{ended_at}&code={code}"

    def all_output(self) -> str:
        self.output += self.capsys.readouterr().out
        return self.output

    def verdicts(self) -> list[str]:
        return re.findall(r"^   (AGREES|DISAGREES|NOT RUN)$", self.all_output(), re.MULTILINE)


@pytest.fixture
def clerk(monkeypatch, capsys):
    fake = FakeClerk(capsys)
    monkeypatch.setattr(settings, "clerk_secret_key", "sk_test_abc")
    monkeypatch.setattr(httpx, "request", fake.request)
    monkeypatch.setattr("builtins.input", fake.input)
    return fake


@pytest.fixture
def closed_stdin(clerk, monkeypatch):
    monkeypatch.setattr("builtins.input", REAL_INPUT)
    monkeypatch.setattr("sys.stdin", io.StringIO(""))


@pytest.mark.parametrize("mode", [[], ["--keep", "kept.json"], ["--expired", "kept.json"]])
def test_a_production_key_is_refused_with_no_request(clerk, monkeypatch, capsys, tmp_path, mode):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(settings, "clerk_secret_key", "sk_live_abc")

    assert main(mode) == 1

    written = capsys.readouterr()
    assert len(written.err.splitlines()) == 1
    assert written.out == ""
    assert clerk.requests == []
    assert list(tmp_path.iterdir()) == []


def test_a_clerk_that_does_all_flashy_relies_on_agrees_on_every_occasion(clerk):
    assert main([]) == 0

    assert clerk.verdicts() == ["AGREES"] * len(OCCASIONS)
    assert clerk.users == {"user_dev"}
    assert clerk.registered > 0
    assert clerk.clients == {}


def test_no_token_is_printed(clerk):
    main([])

    output = clerk.all_output()
    for approval in clerk.approvals:
        for token in (*approval["issued"], approval["refresh_token"]):
            assert token not in output


def test_a_disagreeing_occasion_is_printed_and_the_later_ones_still_run(clerk):
    clerk.refresh_ends_the_previous = False

    assert main([]) == 1

    verdicts = clerk.verdicts()
    assert verdicts[6] == "DISAGREES"
    assert verdicts[:6] + verdicts[7:] == ["AGREES"] * (len(OCCASIONS) - 1)
    assert "the previous proof is good" in clerk.all_output()
    assert clerk.clients == {}


def test_a_client_given_a_code_for_email_disagrees(clerk):
    clerk.refuses_email = False

    assert main([]) == 1

    assert clerk.verdicts()[4] == "DISAGREES"


def test_a_browser_sent_to_log_in_is_no_refusal_of_email(clerk, monkeypatch):
    def logged_out_at_email(prompt=""):
        answer = clerk.input(prompt)
        return (
            "https://example.accounts.dev/sign-in?redirect_url=x" if "error=" in answer else answer
        )

    monkeypatch.setattr("builtins.input", logged_out_at_email)

    assert main([]) == 1

    assert clerk.verdicts()[4] == "DISAGREES"


def test_an_id_not_typed_back_leaves_the_user_and_the_occasion_not_run(clerk, monkeypatch):
    monkeypatch.setattr(
        "builtins.input",
        lambda prompt="": "no" if "to delete this user" in prompt else clerk.input(prompt),
    )

    assert main([]) == 1

    assert clerk.verdicts() == ["AGREES"] * (len(OCCASIONS) - 1) + ["NOT RUN"]
    assert clerk.users == {"user_dev", "user_new"}
    assert "new@example.com" in clerk.all_output()


def test_a_closed_stdin_ends_the_run_at_the_first_approval_and_deletes_every_client(
    clerk, closed_stdin
):
    assert main([]) == 1

    assert clerk.verdicts() == ["AGREES"] + ["NOT RUN"] * (len(OCCASIONS) - 1)
    assert "/oauth/authorize?" in clerk.all_output()
    assert clerk.registered == 1
    assert clerk.clients == {}


def test_a_client_clerk_does_not_delete_is_named_and_the_others_are_deleted(
    clerk, monkeypatch, capsys
):
    def no_answer_for_the_first(method, url, **kwargs):
        if method == "DELETE" and url.endswith("/oa_1"):
            raise httpx.ReadTimeout("timed out")
        return clerk.request(method, url, **kwargs)

    monkeypatch.setattr(httpx, "request", no_answer_for_the_first)

    assert main([]) == 1

    assert clerk.registered > 1
    assert list(clerk.clients) == ["oa_1"]
    assert clerk.clients["oa_1"]["name"] in capsys.readouterr().err


def test_an_interrupt_deletes_every_client(clerk, monkeypatch):
    def interrupt_at_the_third(prompt=""):
        if clerk.registered == 3:
            raise KeyboardInterrupt
        return clerk.input(prompt)

    monkeypatch.setattr("builtins.input", interrupt_at_the_third)

    assert main([]) == 1

    assert clerk.clients == {}
    assert clerk.verdicts()[-1] == "NOT RUN"


def test_keep_leaves_the_approval_and_a_file_its_owner_alone_reads(clerk, tmp_path):
    path = tmp_path / "kept.json"

    assert main(["--keep", str(path)]) == 0

    [approval] = clerk.approvals
    assert json.loads(path.read_text()) == {
        "application_id": "oa_1",
        "client_id": "client_1",
        "proof": next(iter(approval["good"])),
        "refresh_token": approval["refresh_token"],
    }
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert list(clerk.clients) == ["oa_1"]
    assert not approval["ended"]


def test_keep_with_a_closed_stdin_leaves_neither_a_client_nor_a_file(clerk, closed_stdin, tmp_path):
    path = tmp_path / "kept.json"

    assert main(["--keep", str(path)]) == 1

    assert clerk.registered == 1
    assert clerk.clients == {}
    assert not path.exists()


def test_keep_refuses_a_file_that_exists_with_no_request(clerk, tmp_path):
    path = tmp_path / "kept.json"
    path.write_text("another approval")

    assert main(["--keep", str(path)]) == 1

    assert path.read_text() == "another approval"
    assert clerk.requests == []


def _age(path, hours):
    then = time.time() - hours * 3600
    os.utime(path, (then, then))


def test_expired_refuses_a_file_less_than_25_hours_old_with_no_request(clerk, capsys, tmp_path):
    path = tmp_path / "kept.json"
    main(["--keep", str(path)])
    _age(path, 24.9)
    clerk.requests.clear()
    capsys.readouterr()

    assert main(["--expired", str(path)]) == 1

    assert len(capsys.readouterr().err.splitlines()) == 1
    assert clerk.requests == []
    assert path.exists()


def test_expired_hands_the_proof_back_then_deletes_the_client_and_the_file(clerk, tmp_path):
    path = tmp_path / "kept.json"
    main(["--keep", str(path)])
    _age(path, 25.1)

    assert main(["--expired", str(path)]) == 0

    assert clerk.approvals[0]["ended"]
    assert "The refresh token no longer works: 400" in clerk.all_output()
    assert clerk.clients == {}
    assert not path.exists()


def test_expired_keeps_the_file_when_clerk_does_not_answer(clerk, monkeypatch, tmp_path):
    path = tmp_path / "kept.json"
    main(["--keep", str(path)])
    _age(path, 25.1)

    def no_answer(*args, **kwargs):
        raise httpx.ConnectError("connection refused")

    monkeypatch.setattr(httpx, "request", no_answer)

    assert main(["--expired", str(path)]) == 1
    assert path.exists()
