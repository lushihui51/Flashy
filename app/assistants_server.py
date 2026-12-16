"""The MCP server AI assistants reach a user's library through, and every tool it offers. A tool
is a function under `assistant_tool`, whose docstring is what an assistant reads of it."""

import functools
import inspect
import json
import logging
import uuid
from collections import defaultdict
from collections.abc import AsyncIterator, Callable, Collection, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

import anyio.to_thread
from fastapi import FastAPI
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError, UnexpectedToolError
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import ValidationError
from sqlmodel import Session
from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import PlainTextResponse
from starlette.types import Message, Receive, Scope, Send

from app.clerk_oauth import DECKS_SCOPE
from app.config import settings
from app.database import engine
from app.database_ops.card import db_read_cards_for_deck
from app.database_ops.deck import db_read_deck, db_read_deck_listings
from app.database_ops.field_def import db_read_field_defs, db_read_field_defs_for_decks
from app.mastery.config import get_mastery_strategy
from app.models.assistant import AssistantStep
from app.models.assistant_payloads import (
    CardChange,
    CardShown,
    DeckListed,
    DeckShown,
    DeckWhole,
    FieldRename,
    FieldShown,
)
from app.models.card import Card
from app.models.deck import Deck
from app.models.deck_payloads import (
    DeckBatchEdit,
    FieldDefBatchCreate,
    FieldDefBatchOps,
    FieldDefBatchUpdate,
)
from app.models.field_def import FieldDef, FieldDefCreate, FieldType
from app.refusals import Refusal, ThingNotFound
from app.services.assistant import AdmittedAssistant, Admission, StepTooLow, admit, require_step
from app.services.card_change import change_cards as change_cards_service
from app.services.card_create import create_cards
from app.services.card_values import CardValuesError, is_blank
from app.services.deck_batch_edit import apply_deck_batch_edit
from app.services.deck_create import create_deck_atomic
from app.services.deletion import delete_cards as delete_cards_service
from app.services.deletion import delete_deck as delete_deck_service
from app.services.deletion import delete_fields as delete_fields_service

MCP_PATH = "/mcp"
DOCUMENT_PATH = "/.well-known/oauth-protected-resource/mcp"
ASSISTANTS_ROUTE_NAME = "assistants"
DOCUMENT_ROUTE_NAME = "assistants_document"

# The claim of a call's AccessToken that carries the AdmittedAssistant from the proof check to
# the tool.
_CALLER_CLAIM = "caller"


@dataclass(frozen=True)
class RegisteredTool:
    step: AssistantStep
    # What an assistant reads of the tool, its step included.
    description: str
    # Takes the arguments an assistant sends, and raises ToolError for a refusal.
    call: Callable[..., Any]


# Every tool the server offers, by name.
TOOLS: dict[str, RegisteredTool] = {}


def _refusal(payload: dict[str, str | int]) -> ToolError:
    return ToolError(json.dumps(payload, ensure_ascii=False))


def assistant_tool(step: AssistantStep) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Offers a function to AI assistants as a tool that needs `step`, under the function's own
    name. The function takes a session and the caller's user id first, which an assistant never
    sees, then the arguments an assistant sends; its docstring must say to an assistant what it
    does, and the step is added after it. It runs only for an assistant whose step allows it. It
    refuses by raising a Refusal, a ThingNotFound or a plain ValueError; any other error is a
    crash, of which the assistant is told nothing."""

    def register(tool: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(tool)
        def call(**arguments: Any) -> Any:
            access_token = get_access_token()
            assert access_token is not None and access_token.claims is not None
            caller: AdmittedAssistant = access_token.claims[_CALLER_CLAIM]
            with Session(engine) as db:
                try:
                    require_step(db, caller, step)
                    return tool(db, caller.user_id, **arguments)
                except StepTooLow as error:
                    raise _refusal(
                        {"code": error.code, "needed": error.needed, "held": error.held}
                    ) from error
                except Refusal as error:
                    raise _refusal(error.detail) from error
                except ThingNotFound as error:
                    raise _refusal(
                        {"message": f"{error.thing} not found", "id": str(error.id)}
                    ) from error
                except CardValuesError as error:
                    raise _refusal({"message": str(error), "index": error.index}) from error
                except ValidationError:
                    # A ValueError, but of data this module built, so a crash.
                    raise
                except ValueError as error:
                    raise _refusal({"message": str(error)}) from error

        # The server offers the arguments it reads from the signature.
        signature = inspect.signature(tool, eval_str=True)
        _, _, *seen = signature.parameters.values()
        call.__signature__ = signature.replace(parameters=seen)  # type: ignore[attr-defined]
        call.__annotations__ = {p.name: p.annotation for p in seen} | {
            "return": signature.return_annotation
        }
        TOOLS[tool.__name__] = RegisteredTool(
            step=step,
            description=f'{inspect.getdoc(tool)}\n\nNeeds the step "{step.value.capitalize()}".',
            call=call,
        )
        return tool

    return register


@assistant_tool(AssistantStep.read)
def list_decks(db: Session, user_id: uuid.UUID) -> list[DeckListed]:
    """Lists every deck in the user's library, the one they worked on most recently first, each
    with its id, its name, how many cards it holds and the names of its fields."""
    return [
        DeckListed(
            id=deck.id, name=deck.name, card_count=deck.card_count, field_names=deck.field_names
        )
        for deck in db_read_deck_listings(db, user_id)
    ]


def _fields_shown(fields: list[FieldDef]) -> list[FieldShown]:
    return [FieldShown(id=field.id, name=field.name, type=field.type) for field in fields]


def _deck_shown(db: Session, user_id: uuid.UUID, deck: Deck) -> DeckShown:
    fields = _fields_shown(db_read_field_defs(db, deck.id, user_id))
    return DeckShown(id=deck.id, name=deck.name, fields=fields)


def _card_shown(card: Card, fields: Sequence[FieldDef]) -> CardShown:
    """`fields` are those of the card's deck."""
    held = {value.field_def_id: value.value for value in card.values}
    return CardShown(id=card.id, values={field.id: held.get(field.id, "") for field in fields})


@assistant_tool(AssistantStep.read)
def read_deck(db: Session, user_id: uuid.UUID, deck_id: uuid.UUID) -> DeckWhole:
    """Reads one deck whole: its name, its fields in order, and every card, the one worked on
    most recently first. A card's values are keyed by the id of the field each belongs to, and
    an empty value means the card has none for that field."""
    deck = db_read_deck(db, deck_id, user_id)
    if deck is None:
        raise ThingNotFound("Deck", deck_id)
    fields = db_read_field_defs(db, deck_id, user_id)
    return DeckWhole(
        id=deck.id,
        name=deck.name,
        fields=_fields_shown(fields),
        cards=[_card_shown(card, fields) for card in db_read_cards_for_deck(db, deck_id, user_id)],
    )


@assistant_tool(AssistantStep.make)
def make_deck(db: Session, user_id: uuid.UUID, name: str, fields: list[str]) -> DeckShown:
    """Makes a new deck in the user's library, from its name and the names of its fields in
    order. A deck has at least two fields, each with a name of its own, as "Word" and "Meaning",
    and no other deck of the user's has its name. The deck starts with no card; make_cards fills
    it, with the ids of the fields this returns."""
    deck = create_deck_atomic(
        db,
        user_id,
        name,
        [FieldDefCreate(name=field_name, type=FieldType.text) for field_name in fields],
    )
    return _deck_shown(db, user_id, deck)


@assistant_tool(AssistantStep.make)
def make_cards(
    db: Session, user_id: uuid.UUID, deck_id: uuid.UUID, cards: list[dict[uuid.UUID, str]]
) -> list[uuid.UUID]:
    """Makes new cards in one deck, each given as its values keyed by the id of the field each
    belongs to, and returns their ids in the order given. A field left out is empty on that card,
    and a card has at least one value. It makes all of the cards or none: a refusal names the
    first card refused by its place in the list, counted from 0."""
    return [card.id for card in create_cards(db, user_id, deck_id, cards)]


def _field_name(name: str) -> str:
    if is_blank(name):
        raise ValueError("a field's name must not be blank")
    return name.strip()


def _check_field_order(
    field_order: list[str], field_ids: Collection[uuid.UUID], added: Collection[str]
) -> None:
    """Raises ThingNotFound for an id not among `field_ids`, and ValueError for an entry that is
    neither an id nor, once trimmed, a name in `added`, or for an order that does not hold each of
    both once."""
    ordered: list[uuid.UUID | str] = []
    for entry in field_order:
        if entry.strip() in added:
            ordered.append(entry.strip())
            continue
        try:
            field_id = uuid.UUID(entry)
        except ValueError:
            raise ValueError(
                f'order names "{entry}", which is neither a field\'s id nor a field this call adds'
            ) from None
        if field_id not in field_ids:
            raise ThingNotFound("Field", field_id)
        ordered.append(field_id)
    if len(ordered) != len(field_ids) + len(added) or set(ordered) != {*field_ids, *added}:
        raise ValueError("order must hold each of the deck's fields once, the added ones included")


@assistant_tool(AssistantStep.change)
def change_deck(
    db: Session,
    user_id: uuid.UUID,
    deck_id: uuid.UUID,
    name: str | None = None,
    add_fields: list[str] = [],
    rename_fields: list[FieldRename] = [],
    field_order: list[str] | None = None,
) -> DeckShown:
    """Changes one deck: renames it, and adds, renames and reorders its fields. What is left out
    stays as it is. add_fields holds the names of new fields, which go after the others and are
    empty on every card. field_order holds every field of the deck once, in the new order: each by
    its id, and one this call adds by its name. No two fields of a deck have one name, and fields
    are added before any is renamed. It makes every change or none, and returns the deck's name and
    its fields in order. It deletes nothing: that needs the step "Delete"."""
    deck = db_read_deck(db, deck_id, user_id)
    if deck is None:
        raise ThingNotFound("Deck", deck_id)
    field_ids = {field.id for field in db_read_field_defs(db, deck_id, user_id)}

    added = [_field_name(field_name) for field_name in add_fields]
    if len(set(added)) != len(added):
        raise Refusal("field_name_taken", "two added fields have one name")
    renamed = []
    for rename in rename_fields:
        if rename.id not in field_ids:
            raise ThingNotFound("Field", rename.id)
        renamed.append(FieldDefBatchUpdate(id=rename.id, name=_field_name(rename.name)))
    if field_order is not None:
        _check_field_order(field_order, field_ids, added)

    fields = FieldDefBatchOps(
        create=[
            FieldDefBatchCreate(client_key=field_name, name=field_name, type=FieldType.text)
            for field_name in added
        ],
        update=renamed,
        order=[entry.strip() for entry in field_order or []],
    )
    edit = DeckBatchEdit(name=name, field_defs=fields)
    deck = apply_deck_batch_edit(db, user_id, deck, edit, get_mastery_strategy())
    return _deck_shown(db, user_id, deck)


@assistant_tool(AssistantStep.change)
def change_cards(db: Session, user_id: uuid.UUID, changes: list[CardChange]) -> list[CardShown]:
    """Changes cards of any of the user's decks, each given as its id and its new values keyed by
    the id of the field each belongs to, and returns them whole in the order given. A field left
    out keeps its value, an empty value empties it, and a card keeps at least one value. It changes
    all of the cards or none: a refusal of a card's values names the card by its place in the list,
    counted from 0. It deletes nothing: that needs the step "Delete"."""
    cards = change_cards_service(db, user_id, [(change.id, change.values) for change in changes])
    fields_by_deck: dict[uuid.UUID, list[FieldDef]] = defaultdict(list)
    for field in db_read_field_defs_for_decks(db, {card.deck_id for card in cards}):
        fields_by_deck[field.deck_id].append(field)
    return [_card_shown(card, fields_by_deck[card.deck_id]) for card in cards]


@assistant_tool(AssistantStep.delete)
def delete_cards(db: Session, user_id: uuid.UUID, card_ids: list[uuid.UUID]) -> list[uuid.UUID]:
    """Deletes cards of any of the user's decks, each given by its id. A deleted card is gone for
    good, with the user's mastery of it. It deletes all of the cards or none, and returns their
    ids."""
    delete_cards_service(db, get_mastery_strategy(), user_id, card_ids)
    return card_ids


@assistant_tool(AssistantStep.delete)
def delete_fields(db: Session, user_id: uuid.UUID, field_ids: list[uuid.UUID]) -> list[uuid.UUID]:
    """Deletes fields of any of the user's decks, each given by its id. A deleted field is gone for
    good, with its value on every card and the user's mastery of it. A deck keeps at least two
    fields. It deletes all of the fields or none, and returns their ids."""
    delete_fields_service(db, get_mastery_strategy(), user_id, field_ids)
    return field_ids


@assistant_tool(AssistantStep.delete)
def delete_deck(db: Session, user_id: uuid.UUID, deck_id: uuid.UUID) -> uuid.UUID:
    """Deletes one deck, given by its id. A deleted deck is gone for good, with its cards and the
    user's mastery of them, and is taken out of every practice that holds it. It returns the
    deck's id."""
    deck = db_read_deck(db, deck_id, user_id)
    if deck is None:
        raise ThingNotFound("Deck", deck_id)
    delete_deck_service(db, get_mastery_strategy(), user_id, deck)
    return deck_id


def _admit(token: str) -> Admission | None:
    with Session(engine) as db:
        return admit(db, token)


class _ProofCheck:
    """The library's token verifier, which asks `admit` about the proof of every call."""

    async def verify_token(self, token: str) -> AccessToken | None:
        admission = await anyio.to_thread.run_sync(_admit, token)
        # The library compares addresses less strictly than `admit` does, so a proof for another
        # address is refused here.
        if admission is None or not admission.for_this_server:
            return None
        # A proof without `decks` goes on with the scopes it has, for the library to answer 403.
        return AccessToken(
            token=token,
            client_id=admission.proof.client_id,
            scopes=sorted(admission.proof.scopes),
            resource=settings.assistants_url,
            claims={_CALLER_CLAIM: admission.assistant},
        )


class _Server(MCPServer):
    async def call_tool(self, name: str, arguments: dict[str, Any], context: Any = None) -> Any:
        try:
            return await super().call_tool(name, arguments, context)
        except UnexpectedToolError:
            raise
        except ToolError as error:
            # Arguments that do not fit a tool are refused before its own code runs, in the
            # library's words; an assistant reads every refusal in one form.
            if isinstance(error.__cause__, ValidationError):
                refusal = _refusal({"message": str(error.__cause__)})
                raise ToolError(f"Error executing tool {name}: {refusal}") from error.__cause__
            raise


def _build_server() -> MCPServer:
    root_logger = logging.getLogger()
    handlers, level = root_logger.handlers[:], root_logger.level
    server = _Server(
        "Flashy",
        token_verifier=_ProofCheck(),
        auth=AuthSettings(
            issuer_url=settings.clerk_fapi_url,
            resource_server_url=settings.assistants_url,
            required_scopes=[DECKS_SCOPE],
            validate_token_resource=True,
        ),
        # A subscription would hold a call open.
        subscriptions=False,
    )
    # The library sets up logging for the whole process as it is built, and the web server's
    # every line would be written twice.
    root_logger.handlers[:] = handlers
    root_logger.setLevel(level)
    for name, tool in TOOLS.items():
        server.add_tool(tool.call, name=name, description=tool.description)
    return server


def _host() -> str:
    """The host of `settings.assistants_url`, with its port where it names one."""
    return urlsplit(settings.assistants_url).netloc


class _HandToServer:
    """Hands a request to the running server. One to another host is answered 421 before anyone
    is asked about its proof. Starlette calls an object as an ASGI app, and for every method,
    where it would call a function with a Request."""

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if Headers(scope=scope).get("host") != _host():
            await PlainTextResponse("Invalid Host header", status_code=421)(scope, receive, send)
            return

        async def send_naming_the_scope(message: Message) -> None:
            # The library names no scope to ask for in its 401 and 403, and an assistant asks
            # Clerk for the one it finds there.
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                if "www-authenticate" in headers:
                    headers["www-authenticate"] += f', scope="{DECKS_SCOPE}"'
            await send(message)

        await scope["app"].state.assistants_app(scope, receive, send_naming_the_scope)


def add_assistants_server(app: FastAPI) -> None:
    """Registers the two routes, each handing its whole request to the server
    `assistants_lifespan` built. Call it before `add_frontend`, whose route matches any path."""
    for path, name in (
        (MCP_PATH, ASSISTANTS_ROUTE_NAME),
        (DOCUMENT_PATH, DOCUMENT_ROUTE_NAME),
    ):
        app.router.add_route(path, _HandToServer(), name=name, include_in_schema=False)


@asynccontextmanager
async def assistants_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Builds the assistants' server afresh and runs it for as long as the app runs."""
    assistants_app = _build_server().streamable_http_app(
        streamable_http_path=MCP_PATH,
        json_response=True,
        stateless_http=True,
        # Left out, the library would accept localhost alone.
        transport_security=TransportSecuritySettings(allowed_hosts=[_host()]),
    )
    async with assistants_app.router.lifespan_context(assistants_app):
        app.state.assistants_app = assistants_app
        yield
