# 065 — The assistants' server

## Goal

Outcome: A user connects an AI assistant by approving it, and the assistant reads their decks and cards and makes new ones, all counted as the user's own work.

Scope: The cycle covers the setting `assistants_url`; every call Flashy makes to Clerk for an assistant, and the script that shows what Clerk does with approvals; the tables `assistant` and `assistant_token` and the column `app_user.last_unnamed_assistant_number`; the admission of a proof on every call, which keeps it and makes an assistant's row at a new approval; the server at `/mcp` and the document it publishes; its four tools `list_decks`, `read_deck`, `make_deck` and `make_cards`; and the vocabulary's rows for these. It takes as done by the owner, before T1 is built: `ASSISTANTS_URL=http://localhost:8000/mcp` in the repository root's `.env`; and, in Clerk's development instance, access tokens issued in the opaque format, the address a client names recorded in its proof, both ways a client registers switched on, the scope `decks` made with the description "Your decks and cards. A new assistant can read them and make new ones, and you change how far it goes in Flashy's Settings." and its "Advertised" switch off, and `decks` as the only scope a client may ask for and the only one given by default. It takes as done by the owner, before the docket's branch reaches `main`: the same settings in Clerk's production instance, and `ASSISTANTS_URL` among the Railway service's variables, the app's address followed by `/mcp`. It leaves out the Settings page, the moving of a step and the disconnecting of an assistant, which cycle 066 builds; the handing back to Clerk of a disconnected assistant's proofs and the connecting of one approved again, which cycle 066 builds; the tools that change and delete, which cycle 067 builds; and the sheet that shows how to connect an assistant, which cycle 068 builds.

Judgement: On the dev servers, with `DEV_AUTH_USER_ID` and `VITE_DEV_AUTH` commented out as AGENTS.md switches them, so that Flashy shows the library of the account logged in, the engineer adds `http://localhost:8000/mcp` to Claude Code on the machine the API runs on, opens the address it gives in a browser, logs in with an account of Clerk's development instance, reads in the window "Your decks and cards. A new assistant can read them and make new ones, and you change how far it goes in Flashy's Settings.", and approves; a browser on another machine ends at an address that does not load, which the engineer pastes back into Claude Code. They ask Claude Code for a new deck of two fields and five cards, and find it first in Your library with its five cards, reading as a deck made by hand does. They ask what decks they have, and the answer names them. `assistant` in the dev database holds one row for the account, with the name Claude Code gave and the step `make`, and `assistant_token` holds its proof. The engineer runs `uv run python -m app.scripts.clerk_approvals`, approves where it asks, and reads beside each occasion what Clerk answered and what Flashy relies on.

## Records

- PDR 095: An AI assistant's reach set by its user
- PDR 096: An assistant's work counted as its user's
- PDR 097: An assistant connected by approving it
- ADR 143: One hand-written MCP server for AI assistants
- ADR 144: One service for frontend, API and AI assistants
- ADR 145: Guest reads answered read-only as the example user
- ADR 146: Clerk-issued proofs checked with Clerk on every call
- ADR 147: `decks` as an assistant approval's only scope
- ADR 148: Flashy's own row deciding an assistant's reach
- ADR 149: Kept proofs for ending an assistant's approval
- ADR 150: An assistant known by its Clerk client's name

## Tasks

### T1 — Clerk's answers about an approval

**Status**

- [x]

**Goal**

Flashy can ask Clerk about a proof, read a client's name and hand a proof back, and one script shows a developer what Clerk does on each occasion Flashy relies on.

**Dependencies**

None.

**Files**

- `app/config.py`
- `app/clerk_oauth.py` (new)
- `app/scripts/clerk_approvals.py` (new)
- `tests/api_tests/test_clerk_oauth.py` (new)
- `tests/api_tests/test_clerk_approvals.py` (new)
- `tests/api_tests/test_config.py`
- `.github/workflows/ci.yml`
- `README.md`
- `docs/vocabulary.md`

**Details**

- `Settings` in `app/config.py` must gain `assistants_url: str`, required: the whole address an assistant is given, ending in `/mcp` (ADR 143). The `env:` block of the backend job in `.github/workflows/ci.yml` must gain `ASSISTANTS_URL: http://localhost:8000/mcp`, `test_settings_start_without_a_test_database_url` in `tests/api_tests/test_config.py` must set `ASSISTANTS_URL` and say "six variables" where it says "five", and the `.env` block of `README.md` must gain the line `ASSISTANTS_URL=http://localhost:8000/mcp`.
- `app/clerk_oauth.py` must hold every call the app makes to Clerk for an assistant, through `httpx`, at the addresses below under `CLERK_API_URL` of `app/clerk_users.py`, each with `settings.clerk_secret_key` as a Bearer token and a timeout of `CLERK_TIMEOUT_SECONDS`, `ClerkUnavailable` being that module's own:

```python
PROOF_PREFIX = "oat_"
DECKS_SCOPE = "decks"


@dataclass(frozen=True)
class ClerkProof:
    """What Clerk says of a good proof."""

    token: str
    client_id: str
    clerk_user_id: str
    scopes: frozenset[str]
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
    """One request to Clerk's server API. Raises ClerkUnavailable on any `httpx.HTTPError`."""


def read_proof(token: str) -> ClerkProof | None:
    """Asks Clerk about a proof. None for a token that does not begin with PROOF_PREFIX, with
    no request sent, and for one Clerk does not confirm: any answer but a 2xx, an answer that
    says `revoked` or `expired`, or no answer at all, whatever stopped it."""


def read_client(client_id: str) -> ClerkClient:
    """Clerk's record of the client. Raises ClerkUnavailable on any answer but a 2xx, on no
    answer at all, and when no record bears exactly `client_id`."""


def end_approval(application_id: str, token: str) -> bool:
    """Hands a proof back to Clerk, which ends the approval it was issued under. Whether Clerk
    answered with a 2xx; False on any other answer and on no answer at all, whatever stopped it."""
```

- `read_proof` must send `POST /oauth_applications/access_tokens/verify` with the body `{"access_token": token}`. Clerk's answer names the user in `subject`, the client in `client_id`, the scopes in the list `scopes`, the addresses the proof was issued for in the list `aud`, which can be absent, and its state in the booleans `revoked` and `expired`.
- `read_client` must send `GET /oauth_applications` with the query `name_query` holding the client id, and take from the list `data` of the answer the entry whose `client_id` equals it, never the first: the same query also matches a part of a name. An entry's own id is `id`, its name `name`.
- `end_approval` must send `POST /oauth_applications/{application_id}/revoke_token` with the body `{"token": token}`.
- The script's own calls must live in the script: those to the instance's own endpoints, its `/.well-known/oauth-authorization-server`, its registration, its token endpoint, through one function of the script that a test can replace; and those to Clerk's server API, such as `DELETE /oauth_applications/{application_id}` for a client it registered, through `clerk_request`.
- Nothing in `app/clerk_oauth.py` or the script may write a token or the secret key to a log.
- `app/scripts/clerk_approvals.py`, run as `uv run python -m app.scripts.clerk_approvals` against the Clerk instance whose key `settings.clerk_secret_key` holds, must, before any request, refuse a key that begins with `sk_live_`: one line on stderr and exit status 1.
- The script must print, for each occasion below in this order, its name, what Clerk answered, and what Flashy relies on, and must exit 0 only when every one agrees. It must go on to the next occasion after one that disagrees.
  1. The instance's `/.well-known/oauth-authorization-server`, read from `settings.clerk_fapi_url`, advertises both ways a client registers: it names a `registration_endpoint`, and says `client_id_metadata_document_supported`.
  2. `read_proof` lists a proof's scopes, user and client, and holds `settings.assistants_url` among its addresses.
  3. A client that asks for no scope is given `decks`.
  4. A client that asks for `decks` by name is given `decks`.
  5. A client that asks for `decks` and `email` is refused before any window shows: the developer, still logged in from occasion 2, opens the address the script prints, and it counts as a refusal when no approval window showed and the address the browser ended at carries no `code`. The client registers with `decks` alone, since Clerk refuses to register one that names `email`.
  6. A user who unticks the line gets a proof without `decks`.
  7. A refresh ends the previous proof at once.
  8. A proof three refreshes old, handed back, ends its approval, and Clerk then refuses that approval's refresh token.
  9. The answer to another proof of the approval ended in 8, handed back after it: Flashy relies on nothing here, and the script prints the status and the body.
  10. Two approvals of one client by one user live apart: one handed back leaves the other's proof good.
  11. A token Clerk does not know, handed back as `end_approval` hands one, is answered with 404.
  12. After an ending, the approval window shows again for the same client.
  13. A user deleted at Clerk has every approval ended: the proof is no longer confirmed and the refresh token is refused.
- The script must register its own clients, by self-registration at the instance's `registration_endpoint`, and must delete every one before it exits, on a failure, on a closed stdin and on Ctrl-C alike. A closed stdin must end the run at the approval that was waiting for it, with the occasions not reached printed as not run.
- For each approval the script must print the address to open and read from stdin the address the browser ended at. It must never wait on a listener of its own, since the developer's browser can be on another machine. For occasions 5, 6 and 12 it must say what to do or to look for in the window, and read the answers to 5 and 12 from stdin. For 5 it must say to press nothing if a window does show.
- For occasion 13 the script must ask the developer to sign up in the approval window as a new user, made for the test, and to approve as that user; it must then print that user's Clerk id, from the proof, and email address, from `GET /users/{user_id}`, and delete the user only once the developer types that id back; anything else skips the occasion, which is then printed as not run and does not agree.
- Given `--keep PATH`, the script must run only an approval that it leaves in place, write its client's application id, client id, proof and refresh token to `PATH`, a file readable by its owner alone, and leave that client registered. Given `--expired PATH`, it must refuse a file less than 25 hours old; otherwise it must hand the proof in it back, print what Clerk answered and whether the refresh token still works, then delete the client and the file. These two runs show what a proof past its expiry does, and Flashy relies on neither answer.
- `docs/vocabulary.md` must gain, below the row "The signed-in user", two App rows: Concept "Connecting an AI assistant"; User reads `"Connect an assistant", as the sheet's heading; Flashy's address, in a box that cannot be changed; "Copy"; "Copied ✓", for a moment after a press; "In the AI assistant of your choice, add Flashy with this address." and "Log in to Flashy and approve.", as numbered steps; "Where to add it:", then "Claude" and "ChatGPT", each a link to that assistant's own help page`; Where `Not shown yet`; Code `` `/mcp`; `assistants_url` ``. And Concept "What approving an AI assistant lets it reach"; User reads `"Your decks and cards. A new assistant can read them and make new ones, and you change how far it goes in Flashy's Settings."`; Where `The sign-in service's window where a user approves an AI assistant`; Code `` `decks` ``.

Guidance: each occasion can be a function that takes the client and the proofs it needs and returns what was relied on, what was answered and whether they agree, so a test drives it with `clerk_request` and the script's own function replaced. The approvals are the authorization-code flow with PKCE, `resource` set to `settings.assistants_url` on both the authorize and the token request, at the endpoints the instance's `/.well-known/oauth-authorization-server` names; a redirect address such as `http://localhost:9/callback`, which nothing answers, serves. One approval can serve several occasions: 2, 3 and 7 to 9 fit one.

**Out of scope**

- A test in CI that calls Clerk: never; the script is run by hand.
- A production instance: never; the script refuses its key.
- A line in the approval window in another language than English: never here; Clerk holds one description for a scope, in one language.
- Any use of these calls by the app: T3, and cycle 066 for `end_approval`, which the script alone calls until then.
- Encrypting a token: an unsettled decision.

**Done when**

- In `tests/api_tests/test_clerk_oauth.py`, with `httpx` replaced, cases pass that assert: each function's method, address, body or query, key and timeout; `read_proof` sends nothing for a token without `oat_`, and answers None for a 4xx, a 5xx, a timeout, a refused connection, `revoked` and `expired`; `read_client` takes the entry whose client id is exactly the one asked for when a name that holds it comes first, and raises ClerkUnavailable when none does; `end_approval` answers True for a 200 and False for a 404, a 500, a timeout and a refused connection.
- In `tests/api_tests/test_clerk_approvals.py`, cases pass that assert: a `sk_live_` key exits 1 with one line on stderr and no request sent; an occasion whose answer differs from what is relied on is printed as disagreeing, the later ones still run, and the exit status is 1; every client registered is deleted when stdin closes during the first approval; and `--expired` refuses a file less than 25 hours old with no request sent.
- `uv run python -m app.scripts.clerk_approvals < /dev/null`, run against the development instance, prints occasion 1 as agreeing and the first address to open, exits 1, and leaves in the instance no client it registered. The Debrief says that occasions 2 to 13 wait for the engineer's run, since each needs a person to approve in a browser.
- `uv run pytest tests/api_tests/test_config.py` passes.

**Debrief**

- `uv run pytest tests/api_tests/test_clerk_oauth.py tests/api_tests/test_clerk_approvals.py tests/api_tests/test_config.py -q` prints `45 passed`. `test_clerk_oauth.py` holds every case its line names.
- `test_clerk_approvals.py` holds its four cases: `test_a_production_key_is_refused_with_no_request`, `test_a_disagreeing_occasion_is_printed_and_the_later_ones_still_run`, `test_a_closed_stdin_ends_the_run_at_the_first_approval_and_deletes_every_client` and `test_expired_refuses_a_file_less_than_25_hours_old_with_no_request`. Others drive all thirteen occasions, `--keep` and `--expired` against a fake Clerk that does what Flashy relies on, and check that no token is printed. They show that the script judges as the file says, not what Clerk does.
- `uv run python -m app.scripts.clerk_approvals < /dev/null`, against the development instance, printed occasion 1 as `AGREES`, the first address to open and the other twelve as `NOT RUN`, and exited 1. A search at Clerk for the script's clients then found none. Ctrl-C at the first approval, pressed twice, also left none.
- The engineer ran the script whole against the development instance: occasions 1 to 12 were printed as `AGREES`. Occasion 5 ended at the client's own address with `invalid_scope` and no window; in occasion 9, the other proof of the ended approval was answered 204. Occasion 13 was printed as `NOT RUN`, the user's email address having been typed where the id was asked for; the prompt now shows the id to type. The engineer then ran `check_user_deleted`, the function of occasion 13, alone: with the user deleted, the proof was not confirmed, the refresh was answered 400, and it agreed. So every occasion has agreed, and no one run has yet exited 0.
- `uv run pytest tests/api_tests/test_config.py` passes: `1 passed`.
- The full `uv run pytest` has one failure, `test_every_cited_record_is_active`, which fails the same without this task: `frontend/src/components/shell/GuestScrim.tsx` cites ADR 134, superseded by ADR 151. The file is outside this task's Files, and cycle 068 changes it.
- Departures from guidance: the redirect address is `http://localhost:47813/callback`, since browsers refuse to open port 9. The occasions are functions of one `Run`, which holds what an earlier occasion leaves for a later one. The tests replace `httpx.request`, beneath both `clerk_request` and the script's own `instance_request`, so that "no request sent" covers every request.
- Choices the file left open: occasions 3 and 4 agree only when the proof holds `decks` and nothing else but `offline_access`, which Clerk adds to every client (ADR 147). Occasion 5 disagrees when the browser ended at the sign-in page, since a logged-out browser shows no window either. Occasion 13 skips, and deletes nobody, when the approving user is the one of occasion 2. `--keep` refuses a path that exists.
- To read: `check_user_deleted` in `app/scripts/clerk_approvals.py`, which deletes a user at Clerk, for the two checks before it does.

### T2 — The tables of assistants and their proofs

**Status**

- [x]

**Goal**

The database holds a user's connected assistants, the proofs kept from each and the highest number an unnamed one was given, and an account's deletion takes them all.

**Dependencies**

- T1: `docs/vocabulary.md`, which it shares.

**Files**

- `app/models/assistant.py` (new)
- `app/models/assistant_token.py` (new)
- `app/models/app_user.py`
- `app/models/__init__.py`
- `alembic/versions/<revision>_connected_assistants.py` (new)
- `tests/api_tests/test_account.py`
- `tests/api_tests/test_assistant_tables.py` (new)
- `docs/Flashy-ERD.drawio`
- `docs/vocabulary.md`

**Details**

- The tables must be these (ADR 148, ADR 149, ADR 150), `Assistant` and `AssistantStep` in `app/models/assistant.py` and `AssistantToken` in `app/models/assistant_token.py`:

```python
class AssistantStep(str, Enum):
    """How far a connected assistant may go. Each step includes every one above it here."""

    read = "read"
    make = "make"
    change = "change"
    delete = "delete"

    def includes(self, needed: "AssistantStep") -> bool:
        """Whether an assistant on this step may use a tool that needs `needed`."""


class Assistant(AppModel, TimestampMixin, table=True):
    id: uuid.UUID  # primary key
    user_id: uuid.UUID  # app_user.id, ON DELETE CASCADE
    name: str
    step: AssistantStep  # a String column, as FieldDef.type is
    unnamed_number: int | None


class AssistantToken(AppModel, TimestampMixin, table=True):
    id: uuid.UUID  # primary key
    user_id: uuid.UUID  # app_user.id, ON DELETE CASCADE
    client_id: str
    token: str  # unique
    assistant_id: uuid.UUID | None  # assistant.id, ON DELETE SET NULL
```

- `assistant` must carry a unique constraint on `(user_id, name)` under the name the convention derives, `uq_assistant_user_id`; one on `(user_id, unnamed_number)` named `uq_assistant_user_id_unnamed_number`; and a check named `step_valid` that holds `step` to the four values. `assistant_token` must carry an index on `(user_id, client_id)`.
- `Assistant.step` must start at `make` in the model, and the database must give it no default.
- `AppUser` must gain `last_unnamed_assistant_number: int`, not null, 0 until a number is given, with a server default of 0 so every existing row holds it. Its comment must say that it only ever rises, whatever the user disconnects.
- `Assistant.name` must carry a comment that it is the name Clerk records for the client, or the client's id where the client gave none, and that a row with `unnamed_number` set is never shown by its `name`.
- One migration must add both tables and the column, and its downgrade must remove them.
- Account deletion must change no code: the two cascades from `app_user` take both tables' rows. `_row_counts` in `tests/api_tests/test_account.py` must count `assistant` and `assistant_token`, and the `library` fixture must give the user one of each, and one token with no assistant.
- `docs/Flashy-ERD.drawio` must show both tables, their keys and the new column, as it shows the others.
- `docs/vocabulary.md` must gain, directly below the row "The signed-in user" and above the two rows T1 adds, three App rows: Concept "A connected AI assistant"; User reads `"Let an AI assistant build decks with you."; the assistant's name, or "Unnamed assistant <number>" for one that gave none; "Connected <day>"; "Disconnect"; "Connect an assistant"`; Where `Not shown yet`; Code `` `assistant`; `Assistant`; `unnamed_number`; `last_unnamed_assistant_number` ``. Concept "How far a connected AI assistant may go"; User reads `a track with one knob and four stops, "Read", "Make", "Change" and "Delete"; beneath it, by the knob's place, "Reads your decks and cards.", "Reads your decks and cards, and makes new ones.", "Reads, makes and changes your decks and cards." or "Reads, makes, changes and deletes your decks and cards."`; Where `Not shown yet`; Code `` `read`; `make`; `change`; `delete`; `step_too_low` ``. And Concept "A proof kept from a connected AI assistant"; User reads `—`; Where `—`; Code `` `assistant_token`; `AssistantToken` ``.

**Out of scope**

- Any statement over the two tables: T3.
- Handing a token back to Clerk when an account is deleted: never; Clerk ends a deleted user's approvals.
- A table of a user's numbers, or a disconnected assistant's row kept for its number: never.

**Done when**

- `uv run alembic upgrade head`, then `uv run alembic downgrade -1`, then `uv run alembic upgrade head`, each exit 0 on a `pg_dump` copy of the dev database, and `uv run alembic check` then reports no new upgrade operations.
- The dev database is at the new head, and `SELECT count(*) FROM app_user WHERE last_unnamed_assistant_number <> 0` gives 0 there.
- `test_deletes_every_row_of_the_user_and_the_user_at_clerk` in `tests/api_tests/test_account.py` passes with both tables among its counts.
- In `tests/api_tests/test_assistant_tables.py`, cases pass that assert: a second row of one user and name, and a second of one user and number, are each refused; two rows of one user with no number both stand; a step outside the four is refused; deleting an assistant leaves its token with no assistant; and `AssistantStep.includes` answers True exactly for a step and those before it, over all sixteen pairs.

**Debrief**

- On a `pg_dump` copy of the dev database, `uv run alembic upgrade head`, `uv run alembic downgrade -1` and `uv run alembic upgrade head` each exited 0, and `uv run alembic check` then printed `No new upgrade operations detected.` The copy is dropped.
- The dev database is at `ac82bf471681 (head)`, and the count of `last_unnamed_assistant_number <> 0` there is 0, over 7 users.
- `uv run pytest tests/api_tests/test_assistant_tables.py tests/api_tests/test_account.py -q` prints `30 passed`. `test_deletes_every_row_of_the_user_and_the_user_at_clerk` is among them, with `assistant` and `assistant_token` in its counts, and no code of the deletion changed.
- `test_assistant_tables.py` holds every case its line names, the refusals each matched by the constraint's name, and two more: an assistant starts on `make`, and two users can hold the same name and number.
- `npm run gen:api` left `frontend/src/api/types.ts` unchanged, since no route uses these models yet.
- The full `uv run pytest` prints `494 passed` and the one failure T1's Debrief names, `test_every_cited_record_is_active`, which cycle 068 settles.
- No departure from guidance; the Details hold none.
- For T3: `step` is a String column, so a row read from the database holds a plain `str`, which has no `includes`. `AssistantStep(assistant.step)` gives the step back, and the column's comment says so.
- The ERD was checked by calculation, not seen drawn: no table overlaps another, and no line of the two tables crosses one. `app_user` is wider there, to fit the new column's name, and its line to `review_log` moved right with it. To read: the diagram, opened in draw.io.

### T3 — A proof admitted as its user's assistant

**Status**

- [x]

**Goal**

A good proof is admitted as one assistant of its user and kept, a new approval makes that assistant's row or joins the one with its name, and the row alone answers whether a step is allowed.

**Dependencies**

- T1: `read_proof`, `read_client`, `ClerkProof`, `ClerkClient` and `DECKS_SCOPE` of `app/clerk_oauth.py`, and `settings.assistants_url`; `ClerkUnavailable` is `app/clerk_users.py`'s.
- T2: `Assistant`, `AssistantStep`, `AssistantToken` and `AppUser.last_unnamed_assistant_number`.

**Files**

- `app/services/app_user.py` (new)
- `app/services/assistant.py` (new)
- `app/database_ops/assistant.py` (new)
- `app/database_ops/assistant_token.py` (new)
- `app/database_ops/app_user.py`
- `app/dependencies.py`
- `tests/api_tests/test_assistant_admission.py` (new)

**Details**

- `app/services/app_user.py` must hold the finding and the lazy making of a user's row, taken out of `get_current_app_user` in `app/dependencies.py` with its handling of two first requests at once, and `get_current_app_user` must call it and behave exactly as it does:

```python
def resolve_app_user(db: Session, clerk_user_id: str, timezone: str) -> AppUser:
    """The user's row, made with `timezone` at the first sight of `clerk_user_id`. The stored
    zone of a row that exists is left as it is."""
```

- `app/services/assistant.py` must hold these:

```python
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


def admit(db: Session, token: str) -> Admission | None:
    """Admits the caller of one call by its proof, keeping the proof. None when the call is to be
    refused: Clerk does not confirm the proof, or ADR 149 refuses it."""


def require_step(db: Session, caller: AdmittedAssistant, needed: AssistantStep) -> None:
    """Raises StepTooLow when the assistant's row stands on a step below `needed`, and a plain
    LookupError when the row has gone since the call was admitted."""
```

- `admit` must ask Clerk through `read_proof` on every call, a proof already kept included (ADR 146).
- A proof whose addresses hold no address equal to `settings.assistants_url`, a trailing slash aside, or whose scopes lack `DECKS_SCOPE`, must leave no row of any table, `app_user` included (ADR 146, ADR 147).
- The proof's user must be found or made by `resolve_app_user` with `DEFAULT_TIMEZONE`, since an assistant sends no zone.
- `admit` must read the proofs kept for the user and the client id, and then (ADR 149):
  - where one has no assistant, answer None and keep nothing.
  - where every one has an assistant, admit the call as that assistant, and keep the calling proof with it if it is not kept yet.
  - where none is kept, take the call as a new approval: read the client through `read_client`, find the user's row by the client's name or make one on `make`, and keep the proof with it, all in one transaction. A row found is changed in nothing (ADR 150). When `read_client` raises ClerkUnavailable, answer None and write nothing but the user's row.
- A client gave no name when the name Clerk records for it is empty once trimmed, or equals its client id. Its row must hold the client id as `name`, so that two such clients are two rows, and `unnamed_number`, the value `last_unnamed_assistant_number` takes when one statement raises it by one and returns it, in the transaction that makes the row. Every other row must have `unnamed_number` null and `name` exactly as Clerk records it.
- Two first calls of one client that arrive together must end with one row of `assistant`, both proofs kept with it, and `last_unnamed_assistant_number` raised by at most one; both calls must be admitted. One proof called twice at once must be kept once.
- `require_step` must read the row afresh, so a step moved since the admission holds.
- Nothing in these modules may write a token to a log or an error's message.

Guidance: the race between two first calls can be answered as `get_current_app_user` answers its own, by a rollback and a second read of the winner's row when `uq_assistant_user_id` or `uq_assistant_user_id_unnamed_number` refuses the insert; the rollback gives the number back with it. A proof's insert can be `ON CONFLICT DO NOTHING` on `token`. `app/services/assistant.py` can import `read_proof` and `read_client` by name, so a test replaces them there.

**Out of scope**

- Handing a proof back to Clerk, and admitting again a user and client id whose kept proofs have no assistant: cycle 066.
- A lock or a cache that spares a request to Clerk: never; ADR 146 asks on every call.
- The refusals' HTTP answers: T4.
- The code's message shown to a user: never; an assistant words its own reply.

**Done when**

- In `tests/api_tests/test_assistant_admission.py`, with `read_proof` and `read_client` replaced, cases pass that assert:
  - a first call makes the user's row, with the zone UTC, one assistant on `make` and one kept proof;
  - a second call with a refreshed proof keeps it with the same assistant, and reads no client;
  - a proof for another address, and one without `decks`, leave `app_user`, `assistant` and `assistant_token` empty;
  - a proof Clerk does not confirm is refused though it is kept;
  - a second client with a connected assistant's name joins its row, whose step, moved to `change` before it, stays `change`;
  - a client with an empty name, one with a blank name and one whose name is its client id take 1, 2 and 3; with the third deleted, the next takes 4;
  - a kept proof with no assistant refuses the call and keeps nothing;
  - `read_client` raising ClerkUnavailable refuses the call and leaves no assistant and no proof;
  - two threads' first calls of one unnamed client are both admitted, with one assistant, two proofs and the number 1;
  - `require_step` passes for each step and those before it, raises StepTooLow naming both steps otherwise, and raises LookupError for a row that is gone.
- `uv run pytest tests/api_tests/test_user_timezone.py tests/api_tests/test_guest_reads.py tests/api_tests/test_layering_guard.py` passes with no case of those files changed.

**Debrief**

- `uv run pytest tests/api_tests/test_assistant_admission.py -q` prints `41 passed`, the same on three runs. It holds every case its line names. The two-thread cases hold both calls at `read_client` until each has found no proof kept, so the second insert is refused every time; with the second try taken out of `admit`, they fail.
- Further cases there: a named client's two first calls, and one proof called twice at once, kept once; a trailing slash on a proof's address; two users' assistants of one name; `require_step` for a step moved by another session, and for another user's assistant; an assistant disconnected while its call is being admitted.
- `uv run pytest tests/api_tests/test_user_timezone.py tests/api_tests/test_guest_reads.py tests/api_tests/test_layering_guard.py` prints `32 passed`, and `git diff` shows no change to the three files.
- The full `uv run pytest` prints `535 passed` and the one failure T1's Debrief names, `test_every_cited_record_is_active`, which cycle 068 settles.
- No departure from guidance.
- Choices the file left open: a call whose assistant is disconnected between the read of its kept proofs and the keeping of its own is refused, as the next one would be. `require_step` looks the assistant up by its user too, so another user's assistant is one that is gone.
- To read: `db_stage_keep_assistant_token` in `app/database_ops/assistant_token.py`. A database error's text holds its statement's parameters, here the token, so the function hides them before the error goes on; any later statement that takes a token needs the same.
- To read: the branch of `admit` for a new approval. Its one request to Clerk for the client's name runs with a database connection held, for up to 10 seconds if Clerk is slow, once per new approval.

### T4 — The server, its refusals and its reading tools

**Status**

- [x]

**Goal**

An approved assistant lists its user's decks and reads any one whole at `/mcp`, and a call with no proof, or any proof Flashy refuses, reaches no tool.

**Dependencies**

- T3: `admit`, `require_step`, `Admission`, `AdmittedAssistant` and `StepTooLow` of `app/services/assistant.py`.

**Files**

- `pyproject.toml`
- `uv.lock`
- `app/assistants_server.py` (new)
- `app/models/assistant_payloads.py` (new)
- `app/refusals.py`
- `app/frontend.py`
- `app/main.py`
- `README.md`
- `tests/conftest.py`
- `tests/api_tests/test_assistants_server.py` (new)
- `tests/api_tests/test_route_table.py`

**Details**

- `pyproject.toml` must gain the protocol's Python library as `mcp>=2.3.0,<3`, as a dependency of the app and not of its tests.
- `app/assistants_server.py` must hold the server and every tool, and build no tool from a route (ADR 143):

```python
MCP_PATH = "/mcp"
DOCUMENT_PATH = "/.well-known/oauth-protected-resource/mcp"
ASSISTANTS_ROUTE_NAME = "assistants"
DOCUMENT_ROUTE_NAME = "assistants_document"


def add_assistants_server(app: FastAPI) -> None:
    """Registers the two routes, each handing its whole request to the server
    `assistants_lifespan` built. Call it before `add_frontend`, whose route matches any path."""


@asynccontextmanager
async def assistants_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Builds the assistants' server afresh and runs it for as long as the app runs."""
```

- `app/main.py` must pass the lifespan to its `FastAPI` and call `add_assistants_server` before the frontend is added, whether or not a built frontend exists (ADR 144). In `app/frontend.py` only the comment on `FRONTEND_ROUTE_NAME` and the docstring of `add_frontend` change, which call the frontend's route the one outside `/api`. The server must be built at every startup, and must keep no session between calls.
- The server must accept only the host of `settings.assistants_url`, its port included, and answer any other with 421, which may come after the proof check. Its document must name `settings.assistants_url` as the resource, `settings.clerk_fapi_url` as the one service that issues proofs, and `decks` as the one scope.
- The server must answer 401 for a call with no proof, with a proof `admit` refuses, and with one issued for another address; and 403 for a proof that lacks `decks`. The `WWW-Authenticate` header of both must name the document's address in `resource_metadata` and carry `scope="decks"`.
- The request to Clerk, every database read of the proof check and every tool must run off the event loop.
- Every tool must be registered with the step it needs, by one function of the module that takes the step as a required argument. On every call, before the tool's own code runs, that function must check the calling assistant through `require_step` in the session the tool then uses, and hand the tool that session and the caller's user id; neither may be an argument an assistant sees. The caller must be the one `admit` answered with for this call, carried from the proof check to the tool and never looked up again by the token.
- `app/refusals.py` must gain the one error that says what was not found, whose text is `deck <id> not found` for a deck, as `_raise_for_missing` in `app/services/deletion.py` words it:

```python
class ThingNotFound(LookupError):
    """A thing that does not exist or is not the user's. `thing` is "Deck", "Card" or "Field",
    and `id` the one asked for."""

    thing: str
    id: uuid.UUID
```

- Every refusal must reach the assistant as a tool error whose text ends in one JSON object. A StepTooLow gives `code` `step_too_low`, `needed` and `held`. A Refusal of any other code gives `code` and `message`. A ThingNotFound gives the same two keys whether the thing is another user's or does not exist: `message`, "Deck not found", "Card not found" or "Field not found", and `id`. Any other refused input, a ValueError with no code, gives `message` alone, the error's own text. An error that is none of these is a crash, and nothing of it may reach the assistant; `require_step`'s LookupError is one, since that assistant's next call gets 401.
- Each tool's description must say what it does, and end with the step it needs in the vocabulary's word, as `Needs the step "Read".`
- `list_decks` must need `read`, and return each of the user's decks in the order of `db_read_deck_listings`, with its id, name, count of cards and fields' names. `read_deck` must need `read`, take a deck's id, and return its id and name, its fields in order, each with its id, name and type, and every card in the order of `db_read_cards_for_deck`, each with its id and a value for every field, keyed by the field's id, `""` where it has none. Neither may return a readiness, a mastery, a practice or a run, and neither may write anything.
- An assistant must see these two tools, and the shapes the tools return must be models in `app/models/assistant_payloads.py`:

```python
class DeckListed(AppModel):
    id: uuid.UUID
    name: str
    card_count: int
    field_names: list[str]


class FieldShown(AppModel):
    id: uuid.UUID
    name: str
    type: FieldType


class CardShown(AppModel):
    id: uuid.UUID
    values: dict[uuid.UUID, str]


class DeckShown(AppModel):
    id: uuid.UUID
    name: str
    fields: list[FieldShown]


class DeckWhole(DeckShown):
    cards: list[CardShown]


# list_decks() -> list[DeckListed]
# read_deck(deck_id: uuid.UUID) -> DeckWhole
```
- `tests/api_tests/test_route_table.py` must hold the routes outside `/api` as one list of names and paths, the frontend's, `MCP_PATH`'s and `DOCUMENT_PATH`'s, and fail on any other (ADR 145). Its docstring must say what lets a route join the list: it gives out no user's data, or a test of its own shows that it refuses every caller it should. `test_the_guard_finds_each_kind_of_offending_route` must cover a route at `/mcp` under another name.
- The `client` fixture of `tests/conftest.py` must have the server's sessions open on the test engine.
- `README.md` must say, under "How it is built", that AI assistants a user connects reach their decks and cards through one MCP server in the API's process, which acts as that user; under "Running it locally", that an assistant is pointed at `http://localhost:8000/mcp`; and, under "How it is deployed", that the one service also serves the assistants' server.

Guidance: `MCPServer` of `mcp.server.mcpserver` takes `AuthSettings` with `resource_server_url`, `required_scopes` and `validate_token_resource=True`, and a `token_verifier` whose `verify_token` returns an `AccessToken`; with those it answers the 401, the 403 and the document itself, but writes no `scope` in either header, so the handler of `MCP_PATH` can add it to the response's start message. `verify_token` can run `admit` through `anyio.to_thread.run_sync`; for a proof admitted with no assistant it can return an `AccessToken` with the proof's own address or scopes, which the library then refuses. `streamable_http_app(json_response=True, stateless_http=True, transport_security=…)` answers both paths from its own root, so each route can be a Starlette `Route` whose endpoint is an ASGI object that calls the inner app held on `app.state`; the lifespan enters the inner app's own. The library runs a plain `def` tool on a worker thread and reads a tool's arguments from its signature, so the registering function can wrap the tool in one whose `__signature__` leaves out the session and the user id. `get_access_token` of `mcp.server.auth.middleware.auth_context` gives the calling proof inside a tool, and an `AccessToken`'s `claims` can carry the two ids of the AdmittedAssistant to it. A tool error is a `ToolError`, whose text the library puts after its own words.

**Out of scope**

- `make_deck` and `make_cards`: T5. The tools that change and delete: cycle 067.
- A tool over a practice or a run: never.
- A page of results, or a limit on how many cards `read_deck` returns: never.
- A 403 for a step too low: never; an assistant would ask for an approval that raises no step.
- `/mcp/` with a trailing slash answered by the server: never.

**Done when**

- In `tests/api_tests/test_assistants_server.py`, with `read_proof` and `read_client` replaced, cases pass that assert:
  - no proof, a proof without `oat_`, one Clerk does not confirm, one for another address and one whose kept proofs have no assistant each get 401, and one without `decks` gets 403, each header naming the document and `scope="decks"`, and a tool put on the server for the test runs for none of them;
  - the calling proof is in `assistant_token` before that tool runs;
  - a call with a good proof to a host other than that of `settings.assistants_url` gets 421 and reaches no tool;
  - the document's JSON names the resource, the one issuer and the one scope;
  - `list_decks` and `read_deck` return the user's decks and one deck whole, with no other user's deck, and `read_deck` of another user's deck gives "Deck not found" with the id asked for, as it does for an id no deck has;
  - every tool the server lists is in the registering function's own list with a step, and its description ends with that step's word;
  - a tool that needs `make`, called by an assistant on `read`, gives `step_too_low` with `needed` `make` and `held` `read`, and its code does not run;
  - the app started and stopped twice answers a call each time.
- `uv run pytest tests/api_tests/test_route_table.py` passes.
- On the dev server, once switched to a user's view and once to a guest's as AGENTS.md gives, `curl -si -X POST http://localhost:8000/mcp` answers 401 with `scope="decks"` in `www-authenticate`, and `curl -s http://localhost:8000/.well-known/oauth-protected-resource/mcp` prints the document.

**Debrief**

- `uv run pytest tests/api_tests/test_assistants_server.py -q` passes its 35 cases, which hold every one the line names. With the step check, the refusal of another address, the thread for the proof check or the wording of an argument's refusal taken out in turn, the cases for each fail.
- `uv run pytest tests/api_tests/test_route_table.py` passes. The routes outside `/api` are the list `ROUTES_OUTSIDE_API`, and the case that held the frontend's route alone is now `test_every_route_outside_api_is_on_the_list`.
- On the dev server, switched to a user's view and then to a guest's, `curl -si -X POST http://localhost:8000/mcp` answered `HTTP/1.1 401 Unauthorized` with `resource_metadata="http://localhost:8000/.well-known/oauth-protected-resource/mcp", scope="decks"` both times, and the document printed `{"resource":"http://localhost:8000/mcp","authorization_servers":["https://fast-katydid-31.clerk.accounts.dev"],"scopes_supported":["decks"],"bearer_methods_supported":["header"]}`. A made-up proof, `oat_false`, put to Clerk itself, got 401. Both `.env` files are back as they were.
- `npm run gen:api` left `frontend/src/api/types.ts` unchanged. The full `uv run pytest` prints `570 passed` and the one failure T1's Debrief names, `test_every_cited_record_is_active`, which cycle 068 settles.
- Departure: a proof for another address is refused in `_ProofCheck` and not left to the library. The library compares addresses without regard to case, `admit` does not, so a proof Flashy calls another server's could pass the library with no assistant behind it.
- Departure: the host is checked in the handler of the two routes, before the proof check, so a call to another host asks Clerk nothing, and the document answers 421 to another host too. The library's own check stays, since left out it accepts localhost alone.
- Beyond the guidance: the library refuses arguments that do not fit a tool before the tool's code runs, in text that ends in no JSON, so `_Server.call_tool` gives that refusal the form the others have. The library also adds a handler to the whole process's logging as it is built, which printed each of the web server's lines twice, so `_build_server` puts the logging back.
- To know: the library answers 403 to any call that carries an `Origin` header, which a browser sends and a server does not. An assistant that calls from a page in a browser would need its origin allowed; the Details name none.
- For T5: a tool is a function under `assistant_tool(step)` in `app/assistants_server.py`, taking the session and the user's id first, and `TOOLS` lists every one with its step. Its docstring is what an assistant reads, the step added after it.
- To read: `assistant_tool`, which checks the step, opens the tool's session and words every refusal.

### T5 — Decks and cards an assistant makes

**Status**

- [x]

**Goal**

An assistant makes a deck with its fields and fills any deck of its user with cards, leaving exactly what the same act in the web app leaves.

**Dependencies**

- T1: `read_client` of `app/clerk_oauth.py`.
- T4: the registering function of `app/assistants_server.py`, `app/models/assistant_payloads.py`, and `ThingNotFound` of `app/refusals.py`.

**Files**

- `app/clerk_oauth.py`
- `tests/api_tests/test_clerk_oauth.py`
- `app/assistants_server.py`
- `app/models/assistant_payloads.py`
- `app/services/card_values.py` (new)
- `app/services/card_create.py` (new)
- `app/routers/api/card.py`
- `app/database_ops/card.py`
- `tests/api_tests/test_cards.py`
- `tests/api_tests/test_assistants_server.py`
- `tests/api_tests/test_assistant_parity.py` (new)

**Details**

- What `POST /api/cards` does must move out of its route into `app/services/card_create.py`, and the route and `make_cards` must both call it (ADR 143). The route's answers, its statuses and its details' words must stay exactly as they are.

```python
# app/services/card_values.py
class CardValuesError(ValueError):
    """A card's values were refused. Its text is the detail the card routes answer, word for word;
    `index` is the card's place from 0 among those sent, 0 for a card sent alone."""

    index: int


def reject_unknown_fields(
    values: Mapping[uuid.UUID, str], field_ids: set[uuid.UUID], index: int = 0
) -> None:
    """Raises CardValuesError, with the detail naming the unknown ids, when `values` names a field
    that is not among `field_ids`."""


# app/services/card_create.py
def create_cards(
    db: Session, user_id: uuid.UUID, deck_id: uuid.UUID, cards: Sequence[Mapping[uuid.UUID, str]]
) -> list[Card]:
    """Makes one card of the user's deck for each item, in one transaction, a `""` value for
    every field an item leaves out, and touches the deck. Raises ThingNotFound when the deck is not
    the user's, and CardValuesError for an unknown field or a card with no value; either way
    nothing is written."""
```

- `_reject_unknown_keys` must leave `app/routers/api/card.py`, and `update_card` there must use `reject_unknown_fields`. `db_create_card` in `app/database_ops/card.py` must go if nothing calls it.
- `make_deck` must need `make`, take a name and the fields' names in order, make the deck through `create_deck_atomic`, every field of the type `text`, the one type the deck form offers, and return the deck's id and name and its fields as `read_deck` returns them.
- `make_cards` must need `make`, take a deck's id and the cards, each a value for each field keyed by the field's id, make them through `create_cards`, and return the new cards' ids in the order given. It must make all of them or none, and its error for a refused card, a CardValuesError, must give `index` beside `message`, which the registering function must then do for every CardValuesError.
- An assistant must see the two as:

```python
# make_deck(name: str, fields: list[str]) -> DeckShown
# make_cards(deck_id: uuid.UUID, cards: list[dict[uuid.UUID, str]]) -> list[uuid.UUID]
```

- `tests/api_tests/test_assistant_parity.py` must do each act once through its route as one user and once through its tool as another, over two libraries made alike, and compare everything the two acts left in every table that holds a user's library, with ids and instants replaced by which thing they belong to; it must compare as well whether the act moved the deck's `last_activity_at` and each card's. It must fail for a registered tool whose step is above `read` and that has no act in it.

**Out of scope**

- A field of the type image or audio: a later cycle, the one that lets a user make and fill such a field in the web app.
- A mark on what an assistant made, or a line telling the user of it: never; PDR 096 rejects it.
- Adding a field to a deck that exists: cycle 067, on the step "Change".
- A change to `create_deck_atomic` or to what a route answers: never here.

**Done when**

- In `tests/api_tests/test_assistant_parity.py`, the acts of `make_deck` and of `make_cards` with one card pass, and a case that registers a tool on `make` with no act fails the coverage check.
- In `tests/api_tests/test_assistants_server.py`, cases pass that assert: a deck made and then filled with five cards is returned whole by `read_deck` and is first in `list_decks`; three cards of which the second has no value leave none, with `index` 1; a blank name for a deck gives a `message` and no `code`; a name already taken gives the code `deck_name_taken`, and one field alone `too_few_fields`; a deck of another user's takes no card and gives "Deck not found"; and an assistant on `read` makes nothing.
- `uv run pytest tests/api_tests/test_cards.py tests/api_tests/test_auth_scoping.py tests/api_tests/test_activity_tracking.py` passes with no assertion of those files changed.
- `cd frontend && npm run gen:api && git diff --exit-code src/api` prints nothing and exits 0.
- A client of the protocol's own library, in a test that holds the server in the test's process with Clerk's answers replaced, connects, lists exactly `list_decks`, `read_deck`, `make_deck` and `make_cards`, makes a deck of two fields and five cards and reads it back, and `GET /api/decks` as that user lists it first. The Debrief says that the approval itself and Claude Code's use of the server wait for the engineer, since each needs a person to approve in a browser.

**Debrief**

- `uv run pytest tests/api_tests/test_assistant_parity.py -q` prints `5 passed`: the acts of `make_deck` and of `make_cards` with one card, the coverage check over `TOOLS`, a tool on `make` with no act found by that check, and a case that the libraries compared hold a row in every table. With the tool changed to leave no row for an empty value, to leave the deck's `last_activity_at` where it was, to move a card's, or to make fields of another type, the case of that tool fails each time.
- `uv run pytest tests/api_tests/test_assistants_server.py -q` prints `43 passed`, and holds every case its line names.
- `uv run pytest tests/api_tests/test_cards.py tests/api_tests/test_auth_scoping.py tests/api_tests/test_activity_tracking.py` prints `48 passed`, and `git diff` shows no change to the three files.
- `cd frontend && npm run gen:api && git diff --exit-code src/api` exits 0 with no difference.
- `test_the_protocols_own_client_makes_a_deck_and_reads_it_back` has the protocol's own client connect to the server in the test's process, list exactly the four tools, make a deck of two fields and five cards and read it back; `GET /api/decks` as that user then lists it first.
- The engineer connected Claude Code to the dev server by approving it, had it make the deck "Animals" of two fields and five cards, found it in Your library and had Claude Code name the decks. The dev database then held one `assistant` row for the account, `Claude Code` on `make` with no number, and its proof in `assistant_token`, kept with it. The deck held five cards and ten values and was first by `last_activity_at`.
- The engineer's first approval was refused, and the fault was T1's. Claude Code is known to Clerk by a file its maker hosts, and Clerk leaves such clients out of `GET /oauth_applications` unless asked with `client_id_metadata_document=true`, so `read_client` found no record and `admit` refused the call. With the engineer's go-ahead, `app/clerk_oauth.py` and `tests/api_tests/test_clerk_oauth.py` joined this task's Files: `read_client` now adds that parameter for a client id that is an `https://` address, and `test_a_client_known_by_a_hosted_file_is_asked_for_as_one` holds it to that. Its signature, its errors and the query T1 requires are as they were.
- To know: `app/scripts/clerk_approvals.py` goes through its occasions with clients it registers itself, so none of them would show Clerk changing what it does with a client known by a hosted file.
- The full `uv run pytest` prints `584 passed` and the one failure T1's Debrief names, `test_every_cited_record_is_active`, which cycle 068 settles.
- No departure from guidance; the Details hold none.
- Choices the file left open: `make_cards` with no card makes nothing and does not move the deck. `is_blank` stands beside `reject_unknown_fields` in `app/services/card_values.py`, since the create and the update of a card both ask it.
- To know: cards made in one call share one `last_activity_at`, the instant of their transaction, so among themselves they are listed by id and not in the order given. Cards a person adds one by one are listed last made first. The batch edit of a deck, in one transaction too, already lists its new cards this way.
- For cycle 067: a tool that changes or deletes needs an act in `ACTS` in `test_assistant_parity.py`, or the coverage check fails. The comparison reads every table the database has but `assistant` and `assistant_token`, so a table added later fails it until `_names` can name its rows.
- To read: `create_cards` in `app/services/card_create.py`, which the route and the tool now share.
