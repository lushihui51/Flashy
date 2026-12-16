"""Calls to Clerk's server API about the approvals users give AI assistants, at the Clerk
instance whose secret key `settings.clerk_secret_key` holds. A proof is the OAuth access token
Clerk issues under an approval; a client is the assistant it was issued to."""

from dataclasses import dataclass

import httpx

from app.clerk_users import CLERK_API_URL, CLERK_TIMEOUT_SECONDS, ClerkUnavailable
from app.config import settings

PROOF_PREFIX = "oat_"
DECKS_SCOPE = "decks"


@dataclass(frozen=True)
class ClerkProof:
    """What Clerk says of a good proof."""

    token: str
    client_id: str
    clerk_user_id: str
    scopes: frozenset[str]
    # The server addresses the proof was issued for; empty when its client named none.
    addresses: frozenset[str]


@dataclass(frozen=True)
class ClerkClient:
    """Clerk's record of a client: `application_id` is the id Clerk's API takes in an
    address, and is not the client id a proof names."""

    application_id: str
    client_id: str
    name: str


def clerk_request(
    method: str, path: str, *, json: dict | None = None, params: dict | None = None
) -> httpx.Response:
    """One request to Clerk's server API, `path` beginning with a slash, answered with whatever
    status Clerk gave. Raises ClerkUnavailable on any `httpx.HTTPError`."""
    try:
        return httpx.request(
            method,
            f"{CLERK_API_URL}{path}",
            headers={"Authorization": f"Bearer {settings.clerk_secret_key}"},
            json=json,
            params=params,
            timeout=CLERK_TIMEOUT_SECONDS,
        )
    except httpx.HTTPError as error:
        raise ClerkUnavailable(f"Clerk's {method} {path} raised {error!r}") from error


def read_proof(token: str) -> ClerkProof | None:
    """Asks Clerk about a proof. None for a token that does not begin with PROOF_PREFIX, with
    no request sent, and for one Clerk does not confirm: any answer but a 2xx, an answer that
    says `revoked` or `expired`, or no answer at all, whatever stopped it."""
    if not token.startswith(PROOF_PREFIX):
        return None
    try:
        response = clerk_request(
            "POST", "/oauth_applications/access_tokens/verify", json={"access_token": token}
        )
    except ClerkUnavailable:
        return None
    if not response.is_success:
        return None
    answer = response.json()
    if answer["revoked"] or answer["expired"]:
        return None
    return ClerkProof(
        token=token,
        client_id=answer["client_id"],
        clerk_user_id=answer["subject"],
        scopes=frozenset(answer["scopes"]),
        addresses=frozenset(answer.get("aud") or ()),
    )


def read_client(client_id: str) -> ClerkClient:
    """Clerk's record of the client. Raises ClerkUnavailable on any answer but a 2xx, on no
    answer at all, and when no record bears exactly `client_id`."""
    params = {"name_query": client_id}
    # A client known by a file its maker hosts has that file's address as its id, and Clerk
    # leaves it out of the list unless asked for such clients, which it then lists alone.
    if client_id.startswith("https://"):
        params["client_id_metadata_document"] = "true"
    response = clerk_request("GET", "/oauth_applications", params=params)
    if not response.is_success:
        raise ClerkUnavailable(f"Clerk's GET /oauth_applications answered {response.status_code}")
    # The query also matches a part of a name, and any client can register under a name that
    # holds another's id.
    for entry in response.json()["data"]:
        if entry["client_id"] == client_id:
            return ClerkClient(application_id=entry["id"], client_id=client_id, name=entry["name"])
    raise ClerkUnavailable(f"Clerk has no record of the client {client_id}")


def end_approval(application_id: str, token: str) -> bool:
    """Hands a proof back to Clerk, which ends the approval it was issued under. Whether Clerk
    answered with a 2xx; False on any other answer and on no answer at all, whatever stopped it."""
    try:
        response = clerk_request(
            "POST", f"/oauth_applications/{application_id}/revoke_token", json={"token": token}
        )
    except ClerkUnavailable:
        return False
    return response.is_success
