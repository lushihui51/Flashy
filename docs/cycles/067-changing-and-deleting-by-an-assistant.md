# 067 — Changing and deleting by an assistant

Waits for: 065, the registering function of its `app/assistants_server.py` and the one shape it gives every tool error, its `ThingNotFound`, its `app/models/assistant_payloads.py`, its `reject_unknown_fields`, `CardValuesError` and `create_cards`, and its `tests/api_tests/test_assistant_parity.py`; 066, its knob on Settings and its `PATCH /api/assistants/{assistant_id}`, which raise an assistant's step, and `app/models/assistant_payloads.py` and `tests/api_tests/test_assistants_server.py`, which it shares.

## Goal

Outcome: An assistant changes and deletes decks, fields and cards, only as far as its user has let it.

Scope: The cycle covers five tools of the assistants' server, `change_deck` and `change_cards` on the step "Change", and `delete_cards`, `delete_fields` and `delete_deck` on the step "Delete"; the services those tools and the routes both call; and the test that does each act both ways. It leaves out any tool over a practice or a run, any question Flashy asks before an assistant deletes, and anything on a screen.

Judgement: On the dev servers, with `DEV_AUTH_USER_ID` and `VITE_DEV_AUTH` commented out as AGENTS.md switches them, so that Flashy shows the library of the account logged in, and with Claude Code connected as cycle 065's judgement connects it, the engineer leaves its knob on "Make" and asks it to fix a word on a card: it says that its step is too low, and the card stands. With the knob on "Change" the same request changes the card, and its deck and the card are first in their lists; a request to rename a deck, add a field and put it first does all three, and every card of the deck shows the new field empty. A request to delete a card is refused. With the knob on "Delete", a request for each deletes a card, a field and a deck, and Your library, the deck's page and the practices that held the deck read as they do after the same acts by hand.

## Records

- PDR 095: An AI assistant's reach set by its user
- PDR 096: An assistant's work counted as its user's
- ADR 143: One hand-written MCP server for AI assistants
- ADR 148: Flashy's own row deciding an assistant's reach

## Tasks

### T1 — The tools that change

**Status**

- [x]

**Goal**

An assistant on "Change" renames a deck, adds, renames and reorders its fields and writes cards' values, leaving exactly what the same act in the web app leaves.

**Dependencies**

None.

**Files**

- `app/assistants_server.py`
- `app/models/assistant_payloads.py`
- `app/services/card_change.py` (new)
- `app/routers/api/card.py`
- `app/database_ops/card.py`
- `app/database_ops/deck.py`
- `tests/api_tests/test_cards.py`
- `tests/api_tests/test_assistants_server.py`
- `tests/api_tests/test_assistant_parity.py`

**Details**

- What `PATCH /api/cards/{card_id}` does must move out of its route into `app/services/card_change.py`, and the route and `change_cards` must both call it (ADR 143). The route's answers, its statuses and its details' words must stay exactly as they are.

```python
def change_cards(
    db: Session, user_id: uuid.UUID, changes: Sequence[tuple[uuid.UUID, Mapping[uuid.UUID, str]]]
) -> list[Card]:
    """Writes each card's values given, leaves its others as they are, and touches each card and
    each card's deck, in one transaction. Raises ThingNotFound for a card that is not the
    user's, and CardValuesError for a field not of the card's deck, a card that would be left with
    no value, or, with the text `card is named twice` and the `index` of its second
    place, a card named twice; either way nothing is
    written."""
```

- `app/database_ops/deck.py` must gain `db_read_decks(db: Session, deck_ids: Collection[uuid.UUID], user_id: uuid.UUID) -> list[Deck]`, which reads those of the decks that are the user's in one statement, and `change_cards` must touch the decks it answers, however many cards change.
- `change_cards` the tool must need `change`, take the cards, each its id and the new values keyed by the field's id, and return the changed cards as `read_deck` returns one. It must change all of them or none, and its error for refused values must carry `index`.
- `change_deck` must need `change` and take the deck's id and, each left out when it is not to change: a new name; the names of fields to add; the fields to rename, each its id and its new name; and the whole order of the deck's fields, each entry a field's id, or the name of a field this call adds. It must go through `apply_deck_batch_edit`, every field it adds of the type `text`, and return the deck's id, its name and its fields in order, each as `read_deck` returns one.
- `change_deck` must refuse a call that adds two fields of one name, once trimmed, as a Refusal of the code `field_name_taken` with the message `two added fields have one name`, before it calls `apply_deck_batch_edit`, and must never pass that a field to delete or a card.
- `change_deck` must check what it was sent against the deck before it calls `apply_deck_batch_edit`, so that none of the words of its `DeckBatchEditValidationError` on a field or an order reaches the assistant; a Refusal it raises, such as `field_name_taken` for a name the deck already holds, goes through as it is. An entry of the order is the name of a field the call adds where the two are equal once trimmed, and a field's id otherwise. An id, in the order or among the fields to rename, that is no field of the deck must give a ThingNotFound for a Field; an entry that is neither must give the `message` `order names "<entry>", which is neither a field's id nor a field this call adds`; and an order that does not hold every field once must give `order must hold each of the deck's fields once, the added ones included`. A blank name, for a field added or renamed, must give `a field's name must not be blank`.
- An assistant must see the two as below, `changes` answered in the order given:

```python
class FieldRename(AppModel):
    id: uuid.UUID
    name: str


class CardChange(AppModel):
    id: uuid.UUID
    values: dict[uuid.UUID, str]


# change_deck(
#     deck_id: uuid.UUID,
#     name: str | None = None,
#     add_fields: list[str] = [],
#     rename_fields: list[FieldRename] = [],
#     field_order: list[str] | None = None,
# ) -> DeckShown
# change_cards(changes: list[CardChange]) -> list[CardShown]
```

- Neither tool's arguments may offer a delete, and each description must say that deleting needs the step "Delete".
- `tests/api_tests/test_assistant_parity.py` must hold an act for each tool: `change_deck` beside `PATCH /api/decks/{deck_id}`, a rename, an added field, a renamed field and a new order in one call; and `change_cards` with one card beside `PATCH /api/cards/{card_id}`.

Guidance: `DeckBatchEdit`'s `client_key` for an added field can be its trimmed name, which then stands for it in `order`. `db_update_card_values` commits; a staging form of it lets one transaction hold several cards, and the committing one goes if nothing calls it.

**Out of scope**

- Deleting a field or a card: T2.
- A field's type changed: never; no path changes one.
- A card moved to another deck: never here; no route does it.
- Any change to `apply_deck_batch_edit`: never here.

**Done when**

- In `tests/api_tests/test_assistant_parity.py`, the two acts pass.
- In `tests/api_tests/test_assistants_server.py`, cases pass that assert: on `make`, both tools give `step_too_low` with `needed` `change`, and the deck and the card stand; on `change`, an added field leaves a `""` value on every card of the deck; two cards of which the second would be left with no value both stand, with `index` 1; another user's card gives "Card not found" with its id, and another user's deck "Deck not found"; two added fields of one name give `field_name_taken`; a name already taken gives `deck_name_taken`, and a field's `field_name_taken`; a field of another deck to rename gives "Field not found" with its id; and an order that leaves out a field gives the `message` above, with nothing written.
- `uv run pytest tests/api_tests/test_cards.py tests/api_tests/test_deck_batch_edit.py tests/api_tests/test_activity_tracking.py` passes with no assertion of those files changed.

**Debrief**

- `uv run pytest tests/api_tests/test_assistant_parity.py -v` prints `7 passed`, among them the acts of `change_deck` and of `change_cards`.
- `uv run pytest tests/api_tests/test_assistants_server.py -q` prints `53 passed`, and `TestChangingTools` there holds every case its line names. Its further cases: cards of two decks changed in one call; a card named twice; a blank name for a deck, for an added field and for a renamed one; and what each tool offers and says of deleting. With any one of fifteen parts of the two tools, `change_cards` the service or `db_read_cards` taken out or altered, a touch, a check, the scope by user, the `index`, the added field's type and each tool's step among them, a case or an act fails each time.
- `uv run pytest tests/api_tests/test_cards.py tests/api_tests/test_deck_batch_edit.py tests/api_tests/test_activity_tracking.py` prints `81 passed`, with no existing line of the three files changed. `test_cards.py` gained `test_card_patch_refusals_word_for_word`, which holds the route's three refusals to their exact statuses and words, and which passed on the route as it was before the move.
- The full `uv run pytest` prints `622 passed` and one failure, `test_every_cited_record_is_active`, as at cycle 066: cycle 068 changes the file it names. `npm run gen:api` left `frontend/src/api/` unchanged.
- No departure from guidance. `db_update_card_values` became `db_stage_update_card_values`, and the committing form is gone.
- Not checked: the two tools on the dev servers, which were not running, and with Claude Code. The cycle's judgement covers both.
- Choices the file left open: `change_cards` refuses the first card at fault in the order given, and with no card it changes nothing and returns nothing. A blank name for the deck reaches the assistant as `name must not be empty`, as from `make_deck`. A field renamed twice in one call keeps the second name, as through the route.
- To know: two fields cannot swap names in one call, and a field cannot be added under a name the same call frees. Both give `field_name_taken`, as through the route, since `apply_deck_batch_edit` adds before it renames and the database checks each name as it is written. The description of `change_deck` tells an assistant the order.
- For T2: `_connect` in `tests/api_tests/test_assistants_server.py` gives the proof of an assistant on a step, and the parity test moves its assistant to the step the tool needs. `test_the_protocols_own_client_makes_a_deck_and_reads_it_back` names the six tools there are now. `db_read_cards` in `app/database_ops/card.py` reads those of several cards that are the user's.

### T2 — The tools that delete

**Status**

- [x]

**Goal**

An assistant on "Delete" deletes cards, fields and decks, leaving exactly what the same act in the web app leaves.

**Dependencies**

- T1: `db_read_decks`, by which it touches each deck, and `app/assistants_server.py`, `app/models/assistant_payloads.py`, `app/routers/api/card.py`, `tests/api_tests/test_assistants_server.py` and `tests/api_tests/test_assistant_parity.py`, which it shares.

**Files**

- `app/assistants_server.py`
- `app/models/assistant_payloads.py`
- `app/services/deletion.py`
- `app/routers/api/card.py`
- `app/routers/api/field_def.py`
- `app/database_ops/deck.py`
- `tests/api_tests/test_deletion.py`
- `tests/api_tests/test_assistants_server.py`
- `tests/api_tests/test_assistant_parity.py`

**Details**

- `delete_card` and `delete_field` of `app/services/deletion.py` must each become the deletion of several in one transaction, which the route calls with one and the tool with those it is given. The routes' answers must stay exactly as they are.

```python
def delete_cards(
    db: Session, strategy: MasteryStrategy, user_id: uuid.UUID, card_ids: Collection[uuid.UUID]
) -> None:
    """Deletes the user's cards with all they take, touches each card's deck and commits. Raises
    ThingNotFound for a card that is not the user's, with nothing deleted."""


def delete_fields(
    db: Session, strategy: MasteryStrategy, user_id: uuid.UUID, field_ids: Collection[uuid.UUID]
) -> None:
    """Deletes the user's fields with all they take, touches each field's deck and commits. Raises
    ThingNotFound for a field that is not the user's, and Refusal("too_few_fields", ...) when a deck
    would keep fewer than two, with nothing deleted."""
```

- Both must delete through one `compute_deletion_impact` then one `apply_deletion`. `_raise_for_missing`, which the first calls, must raise ThingNotFound where it raises LookupError, with the same text and for the same id. `delete_deck` must stay as it is.
- `delete_cards` must need `delete` and take the cards' ids; `delete_fields` must need `delete` and take the fields' ids; `delete_deck` must need `delete` and take one deck's id. Each must return the ids it was given, `delete_deck` the deck's alone, and delete all it was given or nothing. One that is not the user's must give "Card not found", "Field not found" or "Deck not found" with its id.
- An assistant must see the three as:

```python
# delete_cards(card_ids: list[uuid.UUID]) -> list[uuid.UUID]
# delete_fields(field_ids: list[uuid.UUID]) -> list[uuid.UUID]
# delete_deck(deck_id: uuid.UUID) -> uuid.UUID
```

- Each description must say that what is deleted is gone for good, with the user's mastery of it; `delete_fields`' must say that it takes the field's value from every card, and `delete_deck`'s that it takes the deck's cards and takes the deck out of every practice.
- A step too low must be the one thing that stops an assistant from deleting: no tool may ask for a confirmation (PDR 095).
- `tests/api_tests/test_assistant_parity.py` must hold an act for each tool, beside `DELETE /api/cards/{card_id}`, `DELETE /api/fields/{field_id}` and `DELETE /api/decks/{deck_id}`, over a library that holds a practice of the deck, a completed run and an active one, with ratings, and must compare the practices', the runs', the review log's and the mastery log's rows too.

**Out of scope**

- A tool that deletes a practice or a run: never.
- An undo, or a record of what an assistant deleted: an unsettled decision.
- What `compute_deletion_impact` or `apply_deletion` plans or does changed: never here.
- What a user would lose told to the assistant before it deletes: never here.

**Done when**

- In `tests/api_tests/test_assistant_parity.py`, the three acts pass, and every tool the server lists with a step above `read` has an act.
- In `tests/api_tests/test_assistants_server.py`, cases pass that assert: on `change`, each of the three gives `step_too_low` with `needed` `delete`, and every row stands; two cards of which one is another user's both stand, with "Card not found" and that card's id; a field of another user's gives "Field not found"; two fields of a deck of three give `too_few_fields`, and all three stand; and the server lists exactly the nine tools `list_decks`, `read_deck`, `make_deck`, `make_cards`, `change_deck`, `change_cards`, `delete_cards`, `delete_fields` and `delete_deck`.
- `uv run pytest tests/api_tests/test_deletion.py tests/api_tests/test_deck_delete_cascade.py tests/api_tests/test_field_defs.py tests/api_tests/test_cards.py` passes; in `test_deletion.py` nothing changes but its docstring, which names the two functions.
- A client of the protocol's own library, in a test that holds the server in the test's process with Clerk's answers replaced, is refused a change on `make`; after `PATCH /api/assistants/{assistant_id}` to `change` it makes the change and is refused a delete; after a `PATCH` to `delete` it deletes a card, a field and a deck; and `GET /api/decks` as that user then lists what is left. The Debrief says that the same with Claude Code waits for the engineer.

**Debrief**

- `uv run pytest tests/api_tests/test_assistant_parity.py -q` prints `10 passed`: the three acts, the four before them, and the check that every tool above `read` has an act. The library they run over now holds three practices of the deck, a completed run and an active one, each with ratings. Deleting the card takes its ratings, its mastery and its places in both runs. Deleting the field takes the active run that asks it, two of the six mastery rows and one of the three reviews, and changes the practices' configurations and the completed run's copy. Deleting the deck takes both runs and leaves the practices.
- `uv run pytest tests/api_tests/test_assistants_server.py -q` prints `62 passed`. `TestDeletingTools` there holds every case its line names, and `test_the_protocols_own_client_makes_a_deck_and_reads_it_back` holds the server to exactly the nine tools. Further cases: cards, and fields, of two decks deleted in one call; a deck taken out of a practice that keeps its other deck; one thing named twice; and what each tool says. With a touch, the floor of two fields, the ThingNotFound or a tool's step altered, nine ways in all, a case fails each time.
- `uv run pytest tests/api_tests/test_deletion.py tests/api_tests/test_deck_delete_cascade.py tests/api_tests/test_field_defs.py tests/api_tests/test_cards.py` prints `40 passed`, and `test_deletion.py` changes in its docstring alone.
- `test_the_protocols_own_client_goes_as_far_as_its_user_lets_it` passes: the protocol's own client is refused a change on `make`, makes it after the `PATCH` to `change` and is refused a delete, and after the `PATCH` to `delete` deletes a card, a field and a deck. `GET /api/decks` then lists the one deck left, with one card and two fields. The same with Claude Code waits for the engineer.
- The full `uv run pytest` prints `634 passed` and one failure, `test_every_cited_record_is_active`, as at T1: cycle 068 changes the file it names. `npm run gen:api` left `frontend/src/api/` unchanged.
- No departure from guidance; the Details hold none. `app/models/assistant_payloads.py` and `app/database_ops/deck.py` needed no change.

Close calls:

- [ ] The cycle's judgement with Claude Code on the dev servers, which were not running: only the engineer can approve an assistant in a browser and move its knob by hand.
- [ ] No description says that deleting a field also ends the active runs that ask it, or that deleting a deck takes the runs that hold no other deck. The Details list what each must say and name neither, and an assistant cannot warn its user of what it is not told. Read `delete_fields` and `delete_deck` in `app/assistants_server.py`.
- [ ] `delete_deck` answers the deck's id as text alone, where every other tool also answers in the protocol's structured form: the library structures no lone `uuid.UUID`, and the Details fix that return. An assistant reads the text either way. Read `delete_deck` in `app/assistants_server.py` and `_answer` in `tests/api_tests/test_assistants_server.py`.
