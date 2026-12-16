"""An act leaves the same in a library whether its user does it in the web app or an assistant
does it through a tool (ADR 143). Each act here is done once through its route as one user and
once through its tool as another, over two libraries made alike, and everything the two left in
the database is compared."""

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

import pytest
from sqlmodel import Session, SQLModel, select

from app.assistants_server import TOOLS, RegisteredTool, assistant_tool
from app.models.assistant import AssistantStep
from tests.api_tests.test_assistants_server import (
    _answer,
    _connect,
    _make_deck,
    clerk,
    server,
    tools,
)
from tests.conftest import configuration, start_practice

# What connecting an assistant leaves, which is no part of a library.
NOT_OF_A_LIBRARY = {"assistant", "assistant_token"}


@dataclass(frozen=True)
class Act:
    """One act done both ways. Each function is given the library `_make_library` made."""

    by_route: Callable  # (client, library): sends the request the web app sends
    tool_arguments: Callable  # (library): the arguments of the tool's call


ACTS = {
    "make_deck": Act(
        by_route=lambda client, library: client.post(
            "/api/decks",
            json={
                "name": " Colours ",
                "field_defs": [
                    {"name": "Word ", "type": "text"},
                    {"name": "Meaning", "type": "text"},
                ],
            },
        ),
        tool_arguments=lambda library: {"name": " Colours ", "fields": ["Word ", "Meaning"]},
    ),
    "make_cards": Act(
        by_route=lambda client, library: client.post(
            "/api/cards",
            json={"deck_id": library["deck"], "values": {library["word"]: " oiseau "}},
        ),
        tool_arguments=lambda library: {
            "deck_id": library["deck"],
            "cards": [{library["word"]: " oiseau "}],
        },
    ),
    "change_deck": Act(
        by_route=lambda client, library: client.patch(
            f"/api/decks/{library['deck']}",
            json={
                "name": " Beasts ",
                "field_defs": {
                    "create": [{"client_key": "new-1", "name": " Plural ", "type": "text"}],
                    "update": [{"id": library["meaning"], "name": " English "}],
                    "order": ["new-1", library["meaning"], library["word"]],
                },
            },
        ),
        tool_arguments=lambda library: {
            "deck_id": library["deck"],
            "name": " Beasts ",
            "add_fields": [" Plural "],
            "rename_fields": [{"id": library["meaning"], "name": " English "}],
            "field_order": ["Plural", library["meaning"], library["word"]],
        },
    ),
    "change_cards": Act(
        by_route=lambda client, library: client.patch(
            f"/api/cards/{library['card']}", json={"values": {library["word"]: " chatte "}}
        ),
        tool_arguments=lambda library: {
            "changes": [{"id": library["card"], "values": {library["word"]: " chatte "}}]
        },
    ),
}


def _tools_without_an_act(registered: dict[str, RegisteredTool]) -> list[str]:
    return [
        name
        for name, tool in registered.items()
        if tool.step != AssistantStep.read and name not in ACTS
    ]


def _make_library(client) -> dict[str, str]:
    """Two decks, the first with one card, and a practice of the first whose one run is rated
    through: a row in every table that holds a library, and nothing drawn at random."""
    animals = _make_deck(client, "Animals", ("chat", "cat"))
    _make_deck(client, "Verbs", ("aller", "to go"), ("venir", "to come"))
    word, meaning = (field["id"] for field in animals["field_defs"])
    run = start_practice(client, {animals["id"]: configuration([word], [meaning])}, "Practice")
    current = client.get(f"/api/runs/{run['id']}/state").json()["current_card"]
    rated = client.post(
        f"/api/run_cards/{current['run_card_id']}/rate", json={"ratings": {meaning: 4}}
    )
    assert rated.status_code == 200, rated.text
    [card] = animals["cards"]
    return {"deck": animals["id"], "word": word, "meaning": meaning, "card": card["id"]}


@dataclass(frozen=True)
class Library:
    """Everything one user's library holds, read whole from the database."""

    # Each table's rows, with every id written as the name of the thing it belongs to and every
    # instant as "an instant", in an order the ids do not decide.
    rows: dict[str, list[dict]]
    # `last_activity_at` of each deck and card, by the thing's id, beside its name and
    # whether it has moved since the thing was made.
    activity: dict[uuid.UUID, tuple[str, datetime, bool]]


def _read_library(db: Session, user_id: uuid.UUID) -> Library:
    """The rows reached from the user through the foreign keys, over every table the database
    has, so a table added later is compared too. A row whose id this cannot name fails here."""
    db.expire_all()
    tables = {t.name: t for t in SQLModel.metadata.sorted_tables if t.name not in NOT_OF_A_LIBRARY}
    owned: dict[str, list[dict]] = {}
    held: dict[str, set[uuid.UUID]] = {}
    # `sorted_tables` gives a table after those it references.
    for name, table in tables.items():
        rows = [dict(row) for row in db.execute(select(table)).mappings()]
        if name == "app_user":
            rows = [row for row in rows if row["id"] == user_id]
        else:
            rows = [
                row
                for row in rows
                if any(
                    row[key.parent.name] in held.get(key.column.table.name, ())
                    for key in table.foreign_keys
                )
            ]
        owned[name] = rows
        held[name] = {row["id"] for row in rows if "id" in row}

    names = _names(owned)

    def written(table: str, column: str, value):
        if (table, column) == ("app_user", "clerk_user_id"):
            return "the user's"
        if isinstance(value, uuid.UUID):
            return names[value]
        if isinstance(value, datetime):
            return "an instant"
        if isinstance(value, list):
            return [written(table, column, item) for item in value]
        return value

    return Library(
        rows={
            table: sorted(
                ({c: written(table, c, value) for c, value in row.items()} for row in rows),
                key=repr,
            )
            for table, rows in owned.items()
        },
        activity={
            row["id"]: (
                names[row["id"]],
                row["last_activity_at"],
                row["last_activity_at"] > row["created_at"],
            )
            for table in ("deck", "card")
            for row in owned[table]
        },
    )


def _names(owned: dict[str, list[dict]]) -> dict[uuid.UUID, str]:
    """A name for each row's id, made of what the user put there and never of an id."""
    names = {row["id"]: "the user" for row in owned["app_user"]}
    for deck in owned["deck"]:
        names[deck["id"]] = f"deck {deck['name']!r}"
    for field in owned["field_def"]:
        names[field["id"]] = f"field {field['name']!r} of {names[field['deck_id']]}"
    for card in owned["card"]:
        values = sorted(
            (names[value["field_def_id"]], value["value"])
            for value in owned["card_field_value"]
            if value["card_id"] == card["id"]
        )
        names[card["id"]] = f"card {values} of {names[card['deck_id']]}"
    for practice in owned["practice"]:
        names[practice["id"]] = f"practice {practice['name']!r}"
    for row in owned["practice_configuration"]:
        names[row["id"]] = f"{names[row['practice_id']]} asking {names[row['deck_id']]}"
    by_start = sorted(owned["run"], key=lambda run: run["created_at"])
    for number, run in enumerate(by_start, start=1):
        names[run["id"]] = f"run {number}, of {names[run['practice_id']]}"
    for row in owned["run_configuration"]:
        names[row["id"]] = f"{names[row['run_id']]} asking {names[row['deck_id']]}"
    for row in owned["run_card"]:
        names[row["id"]] = f"place {row['position']} in {names[row['run_id']]}"
    for table in ("review_log", "mastery_log"):
        for row in owned[table]:
            names[row["id"]] = (
                f"{table} of {names[row['field_def_id']]} on {names[row['card_id']]} "
                f"at {names[row['review_group_id']]}"
            )
    return names


def _what_moved(before: Library, after: Library) -> list[tuple[str, str]]:
    """For each deck and card there is after an act, by name, what became of its
    `last_activity_at`."""
    moved = []
    for id, (name, at, since_made) in after.activity.items():
        if id in before.activity:
            moved.append((name, "moved" if at > before.activity[id][1] else "left"))
        else:
            moved.append((name, "made, then moved" if since_made else "made"))
    return sorted(moved)


@pytest.fixture
def two_libraries(db, client, act_as, existing_user, other_user):
    """existing_user's library and other_user's, made alike, as the ids each act names."""
    libraries = []
    for user in (existing_user, other_user):
        act_as(user)
        libraries.append(_make_library(client))
    assert _read_library(db, existing_user.id).rows == _read_library(db, other_user.id).rows, (
        "two libraries made alike read alike"
    )
    return libraries


def test_the_libraries_compared_hold_a_row_in_every_table(db, existing_user, two_libraries):
    assert all(_read_library(db, existing_user.id).rows.values())


@pytest.mark.parametrize("tool", ACTS)
def test_an_act_leaves_the_same_through_its_route_and_its_tool(
    db,
    client,
    act_as,
    existing_user,
    other_user,
    two_libraries,
    clerk,
    server,
    tool,
):
    by_route, by_tool = two_libraries
    route_before = _read_library(db, existing_user.id)
    tool_before = _read_library(db, other_user.id)

    act_as(existing_user)
    response = ACTS[tool].by_route(client, by_route)
    assert response.is_success, response.text
    token = _connect(db, server, clerk, other_user, TOOLS[tool].step)
    _answer(server, token, tool, **ACTS[tool].tool_arguments(by_tool))

    route_after = _read_library(db, existing_user.id)
    tool_after = _read_library(db, other_user.id)
    assert route_after.rows != route_before.rows, "the act did something"
    assert tool_after.rows == route_after.rows
    assert _what_moved(tool_before, tool_after) == _what_moved(route_before, route_after)


def test_every_tool_that_writes_has_an_act():
    assert _tools_without_an_act(TOOLS) == []


def test_a_tool_that_writes_with_no_act_is_found(tools):
    @assistant_tool(AssistantStep.make)
    def make_nothing(db: Session, user_id: uuid.UUID) -> None:
        """Makes nothing."""

    assert _tools_without_an_act(tools) == ["make_nothing"]
