"""Shows what Clerk does with the approvals users give AI assistants, beside what Flashy relies
on, at the Clerk development instance whose secret key `settings.clerk_secret_key` holds:

    uv run python -m app.scripts.clerk_approvals
    uv run python -m app.scripts.clerk_approvals --keep PATH
    uv run python -m app.scripts.clerk_approvals --expired PATH

With no argument it goes through every occasion Flashy relies on and exits 0 only when Clerk
agrees on each. A person follows along: for each approval it prints an address to open in a
browser, on any machine, and reads back the address the browser ended at. It deletes every
client it registered before it exits, and at the last occasion deletes a user made for it at
Clerk, once that user's id is typed back.

`--keep` makes one approval and leaves it in place, its client registered and its proof and
refresh token in the new file PATH. `--expired`, at least 25 hours later, hands that proof back,
prints what Clerk answers and whether the refresh token still works, then deletes the client
and the file. Either exits 0 once it has done all of that.

A production instance's key is refused, with one line on stderr and exit status 1."""

import argparse
import base64
import hashlib
import json
import os
import secrets
import signal
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

import httpx

from app.clerk_oauth import (
    DECKS_SCOPE,
    PROOF_PREFIX,
    ClerkClient,
    ClerkProof,
    clerk_request,
    end_approval,
    read_client,
    read_proof,
)
from app.clerk_users import CLERK_TIMEOUT_SECONDS, ClerkUnavailable
from app.config import settings

# Nothing answers here: the developer copies the address out of the browser's address bar.
# The port is not one that browsers refuse to open.
REDIRECT_ADDRESS = "http://localhost:47813/callback"
# Clerk gives this scope to every client, whatever it asked for; it opens nothing of the user's.
STAY_APPROVED_SCOPE = "offline_access"
# A proof lasts a day, and the hour over it leaves no doubt that it has expired.
EXPIRED_AFTER_SECONDS = 25 * 60 * 60


class Unanswered(Exception):
    """What an occasion needs from Clerk or from an earlier occasion is missing; its message
    says what, and holds no token."""


class Skipped(Exception):
    """The developer left an occasion out; its message says what that leaves behind."""


@dataclass
class Approval:
    client: ClerkClient
    # Every proof Clerk issued under the approval, oldest first.
    proofs: list[str]
    # The one that works now; None when Clerk gave none.
    refresh_token: str | None


@dataclass(frozen=True)
class Outcome:
    answered: str
    agrees: bool


def instance_request(
    method: str, url: str, *, json: dict | None = None, data: dict | None = None
) -> httpx.Response:
    """One request to the Clerk instance's own endpoints, which take no secret key."""
    return httpx.request(method, url, json=json, data=data, timeout=CLERK_TIMEOUT_SECONDS)


class Run:
    """One run against the instance: the clients it registers, and what one occasion leaves for
    a later one."""

    def __init__(self) -> None:
        # Every client of the run is registered under this name and found again by it.
        self.name = f"Flashy check {secrets.token_hex(4)}"
        self.instance: dict = {}
        self.no_scope_approval: Approval | None = None
        self.decks_approval: Approval | None = None
        self.ended_approval: Approval | None = None
        self.user_id: str | None = None

    def read_instance(self) -> httpx.Response:
        """Reads the document that names the instance's endpoints, which every other method but
        `delete_clients` needs."""
        base = settings.clerk_fapi_url.rstrip("/")
        response = instance_request("GET", f"{base}/.well-known/oauth-authorization-server")
        if response.is_success:
            self.instance = response.json()
        return response

    def endpoint(self, name: str) -> str:
        if name not in self.instance:
            raise Unanswered(f"the instance names no {name}")
        return self.instance[name]

    def register(self, scope: str | None = None) -> ClerkClient:
        """Registers a client that names `scope`, or none. Raises Unanswered when Clerk
        refuses it."""
        body = {
            "client_name": self.name,
            "redirect_uris": [REDIRECT_ADDRESS],
            "token_endpoint_auth_method": "none",
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
        }
        if scope is not None:
            body["scope"] = scope
        response = instance_request("POST", self.endpoint("registration_endpoint"), json=body)
        if not response.is_success:
            raise Unanswered(f"registering a client was answered {shown(response)}")
        return read_client(response.json()["client_id"])

    def open_in_browser(
        self, client: ClerkClient, scope: str | None, what_to_do: str
    ) -> tuple[str, str]:
        """Has the developer open a new authorize address. Returns the address the browser ended
        at and the verifier that a code in it is exchanged with. Raises EOFError when stdin is
        closed."""
        verifier = secrets.token_urlsafe(48)
        digest = hashlib.sha256(verifier.encode()).digest()
        state = secrets.token_urlsafe(16)
        query = {
            "response_type": "code",
            "client_id": client.client_id,
            "redirect_uri": REDIRECT_ADDRESS,
            "state": state,
            "code_challenge": base64.urlsafe_b64encode(digest).rstrip(b"=").decode(),
            "code_challenge_method": "S256",
            "resource": settings.assistants_url,
        }
        if scope is not None:
            query["scope"] = scope
        print(f"   {what_to_do}")
        print(f"   Open: {self.endpoint('authorization_endpoint')}?{urlencode(query)}")
        print(f"   An address at {REDIRECT_ADDRESS} will not load; copy it all the same.")
        while True:
            ended_at = input("   The address the browser ended at: ").strip()
            if urlsplit(ended_at).scheme not in ("http", "https"):
                print("   That is not an address.")
            elif ended_at.startswith(REDIRECT_ADDRESS) and (
                landed_query(ended_at).get("state") != state
            ):
                # Taken, it would be read as this approval's answer.
                print("   That address is another approval's.")
            else:
                return ended_at, verifier

    def approve(self, client: ClerkClient, scope: str | None, what_to_do: str) -> Approval:
        """Has the developer approve the client, which asks for `scope` or for none, and takes
        the first proof. Raises Unanswered when no approval came of it."""
        ended_at, verifier = self.open_in_browser(client, scope, what_to_do)
        code = landed_query(ended_at).get("code")
        if code is None:
            raise Unanswered(f"no approval: the browser ended at {shown_address(ended_at)}")
        response = instance_request(
            "POST",
            self.endpoint("token_endpoint"),
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": REDIRECT_ADDRESS,
                "client_id": client.client_id,
                "code_verifier": verifier,
                "resource": settings.assistants_url,
            },
        )
        if not response.is_success:
            raise Unanswered(f"exchanging the code was answered {shown(response)}")
        answer = response.json()
        return Approval(client, [answer["access_token"]], answer.get("refresh_token"))

    def refresh(self, approval: Approval) -> httpx.Response:
        """Asks for a new proof with the approval's refresh token, and records it when Clerk
        gives one."""
        if approval.refresh_token is None:
            raise Unanswered("Clerk gave the approval no refresh token")
        response = instance_request(
            "POST",
            self.endpoint("token_endpoint"),
            data={
                "grant_type": "refresh_token",
                "refresh_token": approval.refresh_token,
                "client_id": approval.client.client_id,
                "resource": settings.assistants_url,
            },
        )
        if response.is_success:
            answer = response.json()
            approval.proofs.append(answer["access_token"])
            approval.refresh_token = answer.get("refresh_token", approval.refresh_token)
        return response

    def delete_clients(self) -> bool:
        """Deletes every client registered under the run's name, and says on stderr when one may
        be left. Whether none is."""
        # A second Ctrl-C would leave the clients not yet deleted.
        interrupt = signal.signal(signal.SIGINT, signal.SIG_IGN)
        try:
            response = clerk_request("GET", "/oauth_applications", params={"name_query": self.name})
            response.raise_for_status()
            gone = [
                delete_client(entry["id"])
                for entry in response.json()["data"]
                if entry["name"] == self.name
            ]
            deleted = all(gone)
        except Exception:
            deleted = False
        finally:
            signal.signal(signal.SIGINT, interrupt)
        if not deleted:
            print(f'Clients named "{self.name}" may be left at Clerk.', file=sys.stderr)
        return deleted


def delete_client(application_id: str) -> bool:
    """Whether the client is gone, one Clerk no longer knows included; False when Clerk does not
    answer."""
    try:
        response = clerk_request("DELETE", f"/oauth_applications/{application_id}")
    except ClerkUnavailable:
        return False
    return response.is_success or response.status_code == 404


def shown(response: httpx.Response) -> str:
    """Clerk's status and body, for an answer that carries no token."""
    return f"{response.status_code} {response.text}".strip()


def landed_query(address: str) -> dict[str, str]:
    return {name: values[0] for name, values in parse_qs(urlsplit(address).query).items()}


def shown_address(address: str) -> str:
    """The address without its query, which can hold a code, but with the error it carries."""
    parts = urlsplit(address)
    query = landed_query(address)
    errors = [f"{name}: {query[name]}" for name in ("error", "error_description") if name in query]
    return ", ".join([f"{parts.scheme}://{parts.netloc}{parts.path}", *errors])


def answered_yes(question: str) -> bool:
    while True:
        answer = input(f"   {question} [y/n] ").strip().lower()
        if answer in ("y", "n"):
            return answer == "y"


def confirmed(token: str) -> ClerkProof:
    proof = read_proof(token)
    if proof is None:
        raise Unanswered("Clerk does not confirm the proof it just issued")
    return proof


def needed(approval: Approval | None, occasion: int) -> Approval:
    if approval is None:
        raise Unanswered(f"occasion {occasion} left nothing to go on")
    return approval


def good_or_not(token: str) -> str:
    return "good" if read_proof(token) is not None else "not confirmed"


def is_refusal(response: httpx.Response) -> bool:
    return 400 <= response.status_code < 500


def check_registration(run: Run) -> Outcome:
    response = run.read_instance()
    if not response.is_success:
        return Outcome(shown(response), False)
    endpoint = run.instance.get("registration_endpoint")
    hosted_file = run.instance.get("client_id_metadata_document_supported")
    return Outcome(
        f"registration_endpoint {endpoint}, client_id_metadata_document_supported {hosted_file}",
        bool(endpoint) and hosted_file is True,
    )


def check_proof(run: Run) -> Outcome:
    client = run.register()
    run.no_scope_approval = run.approve(
        client, None, "Log in with an account of the development instance, and approve."
    )
    proof = confirmed(run.no_scope_approval.proofs[0])
    run.user_id = proof.clerk_user_id
    return Outcome(
        f"scopes {sorted(proof.scopes)}, user {proof.clerk_user_id}, client {proof.client_id}, "
        f"addresses {sorted(proof.addresses)}",
        bool(proof.scopes)
        and bool(proof.clerk_user_id)
        and proof.client_id == client.client_id
        and settings.assistants_url in proof.addresses,
    )


def scopes_outcome(approval: Approval) -> Outcome:
    scopes = confirmed(approval.proofs[0]).scopes
    return Outcome(f"scopes {sorted(scopes)}", scopes - {STAY_APPROVED_SCOPE} == {DECKS_SCOPE})


def check_no_scope(run: Run) -> Outcome:
    return scopes_outcome(needed(run.no_scope_approval, 2))


def check_decks_scope(run: Run) -> Outcome:
    run.decks_approval = run.approve(
        run.register(DECKS_SCOPE), DECKS_SCOPE, "Approve with the same account."
    )
    return scopes_outcome(run.decks_approval)


def check_other_scope(run: Run) -> Outcome:
    ended_at, _ = run.open_in_browser(
        run.register(DECKS_SCOPE),
        f"{DECKS_SCOPE} email",
        "Open it in the browser still logged in from occasion 2, and look whether a window asks "
        "you to approve. If one does, press nothing in it, and copy the address it stands at.",
    )
    window = answered_yes("Did a window ask you to approve?")
    # A browser that was logged out is sent to log in, which says nothing of the scope.
    logged_out = "/sign-in" in urlsplit(ended_at).path
    return Outcome(
        f"{'a' if window else 'no'} window, and the browser ended at {shown_address(ended_at)}"
        + (", so it was not logged in" if logged_out else ""),
        not window and not logged_out and "code" not in landed_query(ended_at),
    )


def check_unticked(run: Run) -> Outcome:
    approval = run.approve(
        run.register(DECKS_SCOPE),
        DECKS_SCOPE,
        'Untick the line that begins "Your decks and cards.", leave the rest, and approve.',
    )
    scopes = confirmed(approval.proofs[0]).scopes
    return Outcome(f"scopes {sorted(scopes)}", DECKS_SCOPE not in scopes)


def refresh_or_raise(run: Run, approval: Approval) -> None:
    response = run.refresh(approval)
    if not response.is_success:
        raise Unanswered(f"refreshing the proof was answered {shown(response)}")


def check_refresh(run: Run) -> Outcome:
    approval = needed(run.no_scope_approval, 2)
    refresh_or_raise(run, approval)
    previous = good_or_not(approval.proofs[-2])
    new = confirmed(approval.proofs[-1])
    return Outcome(
        f"the previous proof is {previous}, the new one good, for {sorted(new.addresses)}",
        previous == "not confirmed",
    )


def check_old_proof_ends(run: Run) -> Outcome:
    approval = needed(run.no_scope_approval, 2)
    while len(approval.proofs) < 4:
        refresh_or_raise(run, approval)
    ended = end_approval(approval.client.application_id, approval.proofs[-4])
    if ended:
        run.ended_approval = approval
    latest = good_or_not(approval.proofs[-1])
    refreshed = run.refresh(approval)
    return Outcome(
        f"the hand-back was {'confirmed' if ended else 'not confirmed'}, the latest proof is "
        f"{latest}, and the refresh was answered {refreshed.status_code}",
        ended and latest == "not confirmed" and is_refusal(refreshed),
    )


def hand_back(application_id: str, token: str) -> httpx.Response:
    """Sends what `end_approval` sends, for Clerk's own answer, which it does not give."""
    return clerk_request(
        "POST", f"/oauth_applications/{application_id}/revoke_token", json={"token": token}
    )


def check_second_hand_back(run: Run) -> Outcome:
    approval = needed(run.ended_approval, 8)
    response = hand_back(approval.client.application_id, approval.proofs[-1])
    return Outcome(shown(response).replace(approval.proofs[-1], "<the proof>"), True)


def check_two_approvals(run: Run) -> Outcome:
    one = needed(run.decks_approval, 4)
    other = run.approve(one.client, DECKS_SCOPE, "Approve once more with the same account.")
    users = {confirmed(approval.proofs[-1]).clerk_user_id for approval in (one, other)}
    if len(users) != 1:
        raise Unanswered("the two approvals are two users'")
    ended = end_approval(one.client.application_id, one.proofs[-1])
    first, second = (good_or_not(approval.proofs[-1]) for approval in (one, other))
    return Outcome(
        f"the hand-back was {'confirmed' if ended else 'not confirmed'}, the proof handed back "
        f"is {first}, the other {second}",
        ended and first == "not confirmed" and second == "good",
    )


def check_unknown_token(run: Run) -> Outcome:
    response = hand_back(
        run.register().application_id, f"{PROOF_PREFIX}{secrets.token_urlsafe(24)}"
    )
    return Outcome(shown(response), response.status_code == 404)


def check_window_after_ending(run: Run) -> Outcome:
    approval = needed(run.ended_approval, 8)
    run.approve(
        approval.client,
        None,
        "Open it with the same account, look whether a window asks you to approve, and approve "
        "if it does.",
    )
    window = answered_yes("Did a window ask you to approve?")
    return Outcome("the window showed" if window else "no window showed", window)


def check_user_deleted(run: Run) -> Outcome:
    approval = run.approve(
        run.register(DECKS_SCOPE),
        DECKS_SCOPE,
        "In a private window, sign up as a new user made for this test, and approve as that user. "
        "The user will be deleted.",
    )
    user_id = confirmed(approval.proofs[0]).clerk_user_id
    if user_id == run.user_id:
        raise Skipped(f"{user_id} is the user of occasion 2, not a new one, and was left alone")
    user = clerk_request("GET", f"/users/{user_id}")
    if not user.is_success:
        raise Unanswered(f"reading the user {user_id} was answered {shown(user)}")
    emails = ", ".join(entry["email_address"] for entry in user.json()["email_addresses"])
    print(f"   The user to delete at Clerk: {user_id}, {emails}")
    if input(f"   Type {user_id} to delete this user, anything else to skip: ").strip() != user_id:
        raise Skipped(f"the user {user_id} was left at Clerk")
    deleted = clerk_request("DELETE", f"/users/{user_id}")
    if not deleted.is_success:
        raise Unanswered(f"deleting the user {user_id} was answered {shown(deleted)}")
    proof = good_or_not(approval.proofs[-1])
    refreshed = run.refresh(approval)
    return Outcome(
        f"the proof is {proof}, and the refresh was answered {refreshed.status_code}",
        proof == "not confirmed" and is_refusal(refreshed),
    )


@dataclass(frozen=True)
class Occasion:
    name: str
    relied_on: str
    check: Callable[[Run], Outcome]


OCCASIONS = (
    Occasion(
        "The ways a client registers",
        "a registration_endpoint, and client_id_metadata_document_supported True",
        check_registration,
    ),
    Occasion(
        "What Clerk says of a proof",
        "its scopes, its user, its client, and the address it was issued for, "
        f"{settings.assistants_url}",
        check_proof,
    ),
    Occasion(
        "A client that asks for no scope",
        f"it is given {DECKS_SCOPE}, and nothing else but {STAY_APPROVED_SCOPE}",
        check_no_scope,
    ),
    Occasion(
        f"A client that asks for {DECKS_SCOPE} by name",
        f"it is given {DECKS_SCOPE}, and nothing else but {STAY_APPROVED_SCOPE}",
        check_decks_scope,
    ),
    Occasion(
        f"A client that asks for {DECKS_SCOPE} and email",
        "it is refused before any window shows, with no code",
        check_other_scope,
    ),
    Occasion("A user who unticks the line", f"the proof lacks {DECKS_SCOPE}", check_unticked),
    Occasion("A refresh", "it ends the previous proof at once", check_refresh),
    Occasion(
        "A proof three refreshes old, handed back",
        "it ends its approval, whose refresh token is then refused",
        check_old_proof_ends,
    ),
    Occasion(
        "Another proof of that ended approval, handed back after it",
        "nothing here",
        check_second_hand_back,
    ),
    Occasion(
        "Two approvals of one client by one user",
        "one handed back leaves the other's proof good",
        check_two_approvals,
    ),
    Occasion("A token Clerk does not know, handed back", "a 404", check_unknown_token),
    Occasion(
        "The same client approved again after an ending",
        "the approval window shows again",
        check_window_after_ending,
    ),
    Occasion(
        "A user deleted at Clerk",
        "the proof is no longer confirmed, and the refresh token is refused",
        check_user_deleted,
    ),
)


def check_occasions(run: Run) -> bool:
    """Goes through every occasion in order, printing each, until stdin closes or Ctrl-C; those
    left are printed as not run. Whether every one agreed."""
    stopped_by: str | None = None
    all_agree = True
    for number, occasion in enumerate(OCCASIONS, start=1):
        print(f"\n{number}. {occasion.name}")
        agrees = False
        if stopped_by is not None:
            answered, verdict = stopped_by, "NOT RUN"
        else:
            try:
                outcome = occasion.check(run)
                answered, agrees = outcome.answered, outcome.agrees
                verdict = "AGREES" if agrees else "DISAGREES"
            except EOFError:
                answered, verdict = "nothing: stdin closed", "NOT RUN"
                stopped_by = answered
                print()
            except KeyboardInterrupt:
                answered, verdict = "nothing: interrupted", "NOT RUN"
                stopped_by = answered
                print()
            except Skipped as skipped:
                answered, verdict = f"nothing: {skipped}", "NOT RUN"
            # An answer of any unexpected shape is a disagreement, and the next occasions still run.
            except Exception as error:
                answered, verdict = f"{type(error).__name__}: {error}", "DISAGREES"
        all_agree = all_agree and agrees
        print(f"   Clerk answered: {answered}")
        print(f"   Flashy relies on: {occasion.relied_on}")
        print(f"   {verdict}")
    return all_agree


def refuse(reason: str) -> int:
    print(reason, file=sys.stderr)
    return 1


def keep(path: Path) -> int:
    """Leaves one approval in place, with what `hand_back_expired` needs of it in `path`."""
    # Made before the approval, so that a path that cannot be written costs no approval, and
    # readable by its owner alone from the start, since it will hold tokens.
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except OSError as error:
        return refuse(f"{path} cannot be made: {error.strerror}.")
    run = Run()
    kept = False
    try:
        with os.fdopen(descriptor, "w") as file:
            run.read_instance()
            approval = run.approve(
                run.register(DECKS_SCOPE),
                DECKS_SCOPE,
                "Log in with an account of the development instance, and approve.",
            )
            if approval.refresh_token is None:
                raise Unanswered("Clerk gave the approval no refresh token")
            json.dump(
                {
                    "application_id": approval.client.application_id,
                    "client_id": approval.client.client_id,
                    "proof": approval.proofs[0],
                    "refresh_token": approval.refresh_token,
                },
                file,
            )
        kept = True
    except (EOFError, KeyboardInterrupt):
        return refuse("\nStopped before the approval; nothing is kept.")
    except Exception as error:
        return refuse(f"Nothing is kept. {type(error).__name__}: {error}")
    finally:
        if not kept:
            path.unlink(missing_ok=True)
            run.delete_clients()
    print(f"\nThe approval is kept in {path}. Run again with --expired {path} in 25 hours.")
    return 0


def hand_back_expired(path: Path) -> int:
    """Hands back the proof `keep` left in `path`. The client and the file stay when Clerk cannot
    be asked, so that the same run can be made again."""
    try:
        age = time.time() - path.stat().st_mtime
        kept = json.loads(path.read_text())
        client = ClerkClient(kept["application_id"], kept["client_id"], name="")
        approval = Approval(client, [kept["proof"]], kept["refresh_token"])
    except (OSError, ValueError, KeyError, TypeError):
        return refuse(f"{path} is not a file that --keep wrote.")
    if age < EXPIRED_AFTER_SECONDS:
        return refuse(f"{path} is less than 25 hours old, so its proof may not have expired.")

    run = Run()
    try:
        run.read_instance()
        response = hand_back(client.application_id, approval.proofs[0])
        answered = shown(response).replace(approval.proofs[0], "<the proof>")
        print(f"The expired proof, handed back, was answered {answered}")
        refreshed = run.refresh(approval)
        works = "still works" if refreshed.is_success else "no longer works"
        print(f"The refresh token {works}: {refreshed.status_code}")
        print("Flashy relies on neither answer.")
        if not delete_client(client.application_id):
            return refuse(f"The client {client.application_id} was not deleted; {path} is kept.")
    except Exception as error:
        return refuse(f"Stopped, and {path} is kept. {type(error).__name__}: {error}")
    path.unlink()
    return 0


def main(argv: list[str] | None = None) -> int:
    """Runs the script with `argv`, `sys.argv[1:]` when None, and returns the exit status."""
    parser = argparse.ArgumentParser(prog="python -m app.scripts.clerk_approvals")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--keep", type=Path, metavar="PATH")
    modes.add_argument("--expired", type=Path, metavar="PATH")
    args = parser.parse_args(argv)

    if settings.clerk_secret_key.startswith("sk_live_"):
        return refuse("This is a production instance's key; the script runs on a development one.")
    if args.keep is not None:
        return keep(args.keep)
    if args.expired is not None:
        return hand_back_expired(args.expired)

    run = Run()
    all_agree = False
    try:
        all_agree = check_occasions(run)
    finally:
        deleted = run.delete_clients()
    return 0 if all_agree and deleted else 1


if __name__ == "__main__":
    sys.exit(main())
