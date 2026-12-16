# 066 — The Settings page

Waits for: 065, its `Assistant`, `AssistantStep` and `AssistantToken`, its `admit`, `require_step` and `StepTooLow`, its `read_proof`, `read_client` and `end_approval`, its server at `/mcp` with the tools `list_decks` and `make_deck`, its `settings.assistants_url`, and `app/main.py`, `app/services/assistant.py`, `app/database_ops/assistant.py`, `app/database_ops/assistant_token.py`, `app/models/assistant_payloads.py`, `tests/conftest.py`, `tests/api_tests/test_assistant_admission.py`, `tests/api_tests/test_assistants_server.py` and `docs/vocabulary.md`, which it shares.

Canvas: https://claude.ai/artifact/DLeabsscsF3opoKxNRUQ8m

## Goal

Outcome: A user sees every connected assistant on a Settings page, sets how far each may go, and disconnects any of them.

Scope: The cycle covers the three routes under `/api/assistants`; "Settings" at the foot of the side menu and the page it opens at `/settings`; on that page the section "AI assistants", with each connected assistant's name, the day it connected, the knob that shows and sets its step, and "Disconnect"; the Privacy page's section "AI assistants"; and the vocabulary's rows for these. The cycle also covers the handing back to Clerk of a disconnected assistant's proofs, and the connecting of one approved again. It leaves out the button "Connect an assistant" and the sheet it opens, which cycle 068 builds; the tools that change and delete, which cycle 067 builds; and a choice of language, which Flashy does not have yet.

Judgement: On the dev servers, with `DEV_AUTH_USER_ID` and `VITE_DEV_AUTH` commented out as AGENTS.md switches them, so that Flashy shows the library of the account logged in, at 390 by 844 and at 1440 by 900, logged in with the account that cycle 065's judgement connected Claude Code to, the engineer opens the side menu, finds "Settings" with a gear at its foot below "Privacy", and opens it. "AI assistants" lists Claude Code with the day it connected and its knob on "Make", as drawings 55 and 59 draw an assistant. They move the knob to "Read", and the sentence beneath reads "Reads your decks and cards."; a deck asked of Claude Code is then refused, and after the knob is back on "Make" it is made. They press "Disconnect": the assistant leaves the list, and Claude Code's next request reaches nothing. They approve it again from Claude Code, and it is back on the list with its knob on "Make". They do this once more on a later day, when Flashy has kept more than one of its proofs. Privacy holds the section "AI assistants" as drawing 17 draws it. Logged out, Settings opens with the heading, the section and no assistant.

## Records

- PDR 094: One Settings page for everything a person sets
- PDR 095: An AI assistant's reach set by its user
- PDR 097: An assistant connected by approving it
- PDR 099: Header actions and each list's own add button
- ADR 148: Flashy's own row deciding an assistant's reach
- ADR 149: Kept proofs for ending an assistant's approval

## Tasks

### T1 — The assistants' routes

**Status**

- [x]

**Goal**

The API answers a user's connected assistants with the address an assistant is given, writes an assistant's step, and disconnects an assistant so that its next call is refused.

**Dependencies**

None.

**Files**

- `app/routers/api/assistant.py` (new)
- `app/database_ops/assistant.py`
- `app/models/assistant_payloads.py`
- `app/main.py`
- `tests/api_tests/test_assistant_routes.py` (new)
- `tests/api_tests/test_guest_reads.py`
- `tests/api_tests/test_auth_scoping.py`
- `frontend/src/api/openapi.json`
- `frontend/src/api/types.ts`

**Details**

- `app/routers/api/assistant.py` must hold the three routes below under `/api/assistants`, `app/main.py` must include them with the others, and the three shapes must be in `app/models/assistant_payloads.py`:

```python
class AssistantRead(AppModel):
    """A connected assistant as Settings lists it. Exactly one of `name` and `unnamed_number`
    is set: an assistant that gave no name has its number and never what Clerk records for it."""

    id: uuid.UUID
    name: str | None
    unnamed_number: int | None
    step: AssistantStep
    connected_day: date


class AssistantsRead(AppModel):
    assistants_url: str
    assistants: list[AssistantRead]


class AssistantUpdate(AppModel):
    step: AssistantStep


# GET /api/assistants, with ViewerDep -> 200 AssistantsRead
# PATCH /api/assistants/{assistant_id}, with CurrentUserDep, body AssistantUpdate -> 204
# DELETE /api/assistants/{assistant_id}, with CurrentUserDep -> 204
```

- `assistants` must come newest `created_at` first and then by id, ascending, and moving a step must move no assistant in it.
- `connected_day` must be the date of `created_at` in the user's stored zone, worked out in the `db_*` read, as `_run_days` in `app/database_ops/run.py` works out a run's.
- A guest must be answered with `assistants_url` and what the example user has, which is no assistant.
- An assistant that is missing or another user's must answer 404 with "Assistant not found" from both writing routes.
- `DELETE` must delete the row and commit, whether or not Clerk can be reached (ADR 148). It must not ask Clerk to end the approval, which T5 adds. The assistant's kept proofs then stand with no assistant, by the table's own rule, and `admit` refuses their next call.
- Neither writing route may touch a deck, a card or a run.
- `READ_REQUESTS` in `tests/api_tests/test_guest_reads.py` must gain `/api/assistants`.

**Out of scope**

- Handing a proof back to Clerk: T5.
- Naming an assistant, or lowering a user's `last_unnamed_assistant_number`: never.
- A sentence for the stand-in of an unnamed assistant: T2; the backend writes none.

**Done when**

- In `tests/api_tests/test_assistant_routes.py`, cases pass that assert: the list's order, and the same order after the older assistant's step is moved; `connected_day` for an assistant made at 23:30 in `America/Los_Angeles`, which is the next day in UTC; an unnamed assistant answered with `name` null and its number, and its client id nowhere in the body; `PATCH` writes the step and `require_step` follows it; a step outside the four answers 422; and after `DELETE` the row is gone, its proofs stand with no assistant, and `admit` answers None for one of them, with `read_proof` replaced.
- In `tests/api_tests/test_auth_scoping.py`, a case passes that asserts 404 for another user's assistant from both writing routes, with its row unchanged.
- `uv run pytest tests/api_tests/test_guest_reads.py tests/api_tests/test_route_table.py` passes.

**Debrief**

- `uv run pytest tests/api_tests/test_assistant_routes.py -q` prints `11 passed`, and holds every case its line names. The case of the list's order has four assistants made at one instant, so it holds the order by id too. With the day worked out in UTC, the client id given as the name, the order by day or by id taken out, or the list left unscoped, a case fails each time.
- `test_assistant_endpoints` in `tests/api_tests/test_auth_scoping.py` passes: both writing routes answer another user 404 with "Assistant not found", and the row keeps its user, name and step. With the user taken out of either statement, it fails.
- `uv run pytest tests/api_tests/test_guest_reads.py tests/api_tests/test_route_table.py -q` prints `12 passed`.
- The full `uv run pytest` prints `596 passed` and one failure, `test_every_cited_record_is_active`, which fails the same without this task: `frontend/src/components/shell/GuestScrim.tsx` cites ADR 134, superseded by ADR 151. The file is outside this task's Files, and cycle 068 changes it.
- No departure from guidance; the Details hold none.
- Not checked: the routes on the dev server, which was not running. The tests call them through the app itself, on the test database.
- For T5: `delete_assistant` in `app/routers/api/assistant.py` calls `db_delete_assistant`, which commits and answers only whether a row went. The client ids its proofs bore must be read before it, since the proofs lose their assistant with the row.
- To read: `db_read_assistants` in `app/database_ops/assistant.py`, the one place that keeps an unnamed assistant's client id from leaving as its name.

### T2 — Settings and its list of assistants

**Status**

- [x]

**Goal**

"Settings" at the foot of the side menu opens a page that lists the user's connected assistants, the most recently connected first, each with its name, the day it connected and "Disconnect".

**Dependencies**

- T1: `GET /api/assistants` and `DELETE /api/assistants/{assistant_id}`.

**Files**

- `frontend/src/api/assistant.ts` (new)
- `frontend/src/components/shell/navItems.ts`
- `frontend/src/components/shell/SideDrawer.test.tsx`
- `frontend/src/components/settings/AssistantBlock.tsx` (new)
- `frontend/src/components/settings/AssistantBlock.test.tsx` (new)
- `frontend/src/pages/SettingsPage.tsx` (new)
- `frontend/src/pages/SettingsPage.test.tsx` (new)
- `frontend/src/App.tsx`
- `docs/vocabulary.md`

**Details**

- Drawings 55 and 59 are a constraint: the first screen of 59 for "Settings" in the menu, its second screen and 55 for the page, save the track and what stands beneath it in each block, which T3 draws.
- `FOOT_NAV_ITEMS` must hold `{ label: 'Settings', to: '/settings', icon: Settings }` after "Privacy", `Settings` from `lucide-react`.
- The menu's foot must show three entries, "About", "Privacy" and "Settings", each drawn as the two there today are, where drawing 59 shows two.
- The page must show nothing where the drawings show the choice of language: "AI assistants" stands directly beneath the heading "Settings", as far below it as the drawings put "Language".
- `/settings` must be a route inside the error-boundary route of `frontend/src/App.tsx`, rendering `SettingsPage`, which a guest and a user alike reach, calls `usePageTitle('Settings')` and has no `Breadcrumb`.
- The page must hold the heading "Settings", then the heading "AI assistants" over "Let an AI assistant build decks with you.", then one block for each assistant in the order the API gives.
- `frontend/src/api/assistant.ts` must export `readAssistants`, `moveAssistantStep(assistantId, step)` and `disconnectAssistant(assistantId)`, as the other modules of `frontend/src/api/` are written. The page must read the list through TanStack Query under the key `['assistants']`, own every mutation, and hand each block its assistant as props.

```tsx
type AssistantBlockProps = {
  assistant: components['schemas']['AssistantRead'];
  onDisconnect: () => void;
  /** Whether a press on "Disconnect" is being answered; a second press then does nothing. */
  disconnecting: boolean;
  /** The sentence for what failed last on this assistant, shown in its block. */
  error?: string;
};
export default function AssistantBlock(props: AssistantBlockProps): ReactNode;
```

- A block must show the assistant's `name`, or "Unnamed assistant <number>" from `unnamed_number`, as "Unnamed assistant 2"; "Connected <day>", the day as the server sends it, as "Connected 2026-11-30"; and "Disconnect". The name must wrap to at most two lines and be shortened with "…" after that, as every name in a list is.
- "Disconnect" must act at the first press, with no question before it, and the list must be read again once it is answered, whether it succeeded or failed. A failure must show in the assistant's block, worded by `failureSentence` with "Assistant not found.".
- With no assistant, the page must show nothing beneath the line "Let an AI assistant build decks with you.", and no sentence such as "No assistants yet.". While the list loads, "Loading assistants…" must stand in its place, drawn as a deck's board draws "Loading fields…", so the user can tell the two apart; when it will not load, "Could not load assistants." must (PDR 099).
- `docs/vocabulary.md` must gain, below the row "What Flashy keeps about a person", three App rows: Concept "The place for settings"; User reads `a gear before "Settings"; "Settings", as the page's heading`; Where `Side menu, at its foot, below "Privacy"; Settings`; Code `` `SettingsPage`; `/settings`; `FOOT_NAV_ITEMS` ``. Concept "The user's AI assistants"; User reads `"AI assistants"`; Where `Settings, as a heading`; Code `` `SettingsPage`; `readAssistants` ``. And Concept "The user's AI assistants still loading"; User reads `"Loading assistants…"`; Where `Settings, under "AI assistants"`; Code `` `SettingsPage` ``. The Where column of "A connected AI assistant" must read `Settings, under "AI assistants"` in place of `Not shown yet`, and its Code column must gain `` `/api/assistants`; `AssistantBlock` ``; the Where column of "A list that will not load" must gain `; Settings`.

Guidance: the drawings' sizes are to be written in rem. The block itself is not tapped, so it has a hairline in `--color-line` and no shadow, and "Disconnect" takes `tappable-sm`. Each "Disconnect" can be told apart for a screen reader by `aria-describedby` on the assistant's name. For the browser check, rows for the user `DEV_AUTH_USER_ID` names can be put in the dev database by hand, and stay.

**Out of scope**

- The track, its stops and the sentence beneath: T3.
- "Connect an assistant", which drawings 55 and 59 show: cycle 068.
- The choice of language in drawings 55 and 59: a later cycle.
- "Notifications" and "About & Privacy" in drawing 59's menu: a later cycle; "About" and "Privacy" stand.
- The page drawn beneath the menu in drawing 59: never changed here.
- A question before "Disconnect": never; approving the assistant again undoes it.
- A mark or a sentence after a disconnect: never; the assistant leaves the list.

**Done when**

- The cases of `SideDrawer.test.tsx` assert the menu's links in order, "Home", "Your library", "All practices", "About", "Privacy", "Settings", and that "Settings" leads to `/settings`, and pass.
- In `frontend/src/pages/SettingsPage.test.tsx`, cases pass that assert: two assistants in the API's order; no assistant, with the line and nothing beneath; "Loading assistants…" while the list loads, and gone once it is there; "Could not load assistants."; "Disconnect" sends one `DELETE` at one press and one more press while it is answered sends none, and the assistant is gone after; a 500 leaves the assistant and shows "Flashy is having trouble right now. Try again in a moment." in its block alone.
- In `frontend/src/components/settings/AssistantBlock.test.tsx`, cases pass that assert a named assistant, "Unnamed assistant 2", and "Connected 2026-11-30".
- In headless Chromium against localhost:5173, as a user and as a guest, at 390 by 844 and at 1440 by 900: the menu opened on a deck's page shows "Settings" last, below "Privacy"; a click on it lands on `/settings`, whose `h1` and tab read "Settings" and "Settings · Flashy". As the user, with two assistants in the dev database of which one has a name of 200 letters, that name takes two lines, nothing scrolls sideways at a 16px and at a 24px root, and "Disconnect" on a third, made for the check, takes it off the page. As the guest, no assistant shows. The builder saves a screenshot of the menu and of the page at 390 by 844 and names their paths in the Debrief.

**Debrief**

- `SideDrawer.test.tsx` passes: its first case holds the six links in order, and a case of its own holds "Settings" to `/settings`.
- `npx vitest run src/pages/SettingsPage.test.tsx` passes its 5 cases, which hold every one the line names. With the hold on a second press, the list's second read after a success or after a failure, "Loading assistants…", "Could not load assistants." or the failure's sentence taken out in turn, a case fails each time.
- `AssistantBlock.test.tsx` passes its 4 cases: the named assistant with "Connected 2026-11-30", "Unnamed assistant 2", the press, and the failure's sentence.
- In headless Chromium, as a user and as a guest, at both sizes: the menu opened on a deck's page lists "Settings" last, below "Privacy", and a click lands on `/settings`, whose `h1` reads "Settings" and tab "Settings · Flashy". As the user, the name of 200 letters, with no space in it, takes two lines and ends in "…", and the page is exactly as wide as the window at a 16px and at a 24px root. "Disconnect" on an assistant made for the check sent one `DELETE`, then one `GET`, and took it off the page, once at each size. As the guest, the page ends at the line "Let an AI assistant build decks with you.". The console showed no error.
- At 390 by 844 the heading, "AI assistants", the line, the first block, its name, its day and "Disconnect" stand where drawing 59 has them, to the pixel, less the height of "Language".
- Screenshots at 390 by 844: the menu in `/tmp/claude-1000/s/134521845417/scratchpad/settings-menu-user-390.png`, and the page in `/tmp/claude-1000/s/134521845417/scratchpad/settings-page-user-390.png`. The same names with `guest`, and with `1440`, hold the others.
- `npx vitest run` over the whole frontend prints `812 passed`, and `npm run lint` and `npm run build` are clean.
- No departure from guidance.
- Choices the file left open: where a block is too narrow for the name beside "Disconnect", as at a 24px root on a phone, "Disconnect" stands beneath the day. The list's "Could not load assistants." shows above the blocks when a later read of the list fails, as in Your library.
- To know: "Disconnect" does not go through `useWriteGuard`. A guest has no assistant, so none is ever drawn for one, and cycle 068 replaces that hook in a task whose Files leave this page out.
- To know: the assistant with the 200 letters stays in the dev database, under the user `DEV_AUTH_USER_ID` names, beside the Claude Code the engineer connected, which the check left alone.
- For T3: the writes on one assistant are in `ConnectedAssistant` in `frontend/src/pages/SettingsPage.tsx`, one for each block, so that two assistants never share a failure or a press being answered. `moveAssistantStep` is written and nothing calls it yet.
- To read: `ConnectedAssistant`, for what it waits on: a success holds the button until the list is back, and a failure shows before it.

### T3 — The knob that sets an assistant's step

**Status**

- [x]

**Goal**

Each assistant on Settings shows its step as one knob on a track of four stops with a sentence saying what it allows, and moving the knob moves the step.

**Dependencies**

- T1: `PATCH /api/assistants/{assistant_id}`.
- T2: `AssistantBlock`, `SettingsPage`, and `moveAssistantStep` of `frontend/src/api/assistant.ts`.

**Files**

- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/src/components/settings/StepTrack.tsx` (new)
- `frontend/src/components/settings/StepTrack.test.tsx` (new)
- `frontend/src/components/settings/AssistantBlock.tsx`
- `frontend/src/components/settings/AssistantBlock.test.tsx`
- `frontend/src/pages/SettingsPage.tsx`
- `frontend/src/pages/SettingsPage.test.tsx`
- `frontend/src/test/setup.ts`
- `docs/vocabulary.md`

**Details**

- Drawings 55, 59's second screen and 65 are a constraint on the track, its stops, the words beneath them and the sentence: on "Make", on "Change" and on "Delete".
- The track must be drawn with `@radix-ui/react-slider`, the one package added, set to four stops:

```tsx
type Step = components['schemas']['AssistantStep'];

type StepTrackProps = {
  step: Step;
  /** The id of the element that names the assistant, which names the knob. */
  labelledBy: string;
  /** Called once, when the knob is let go on another step than `step`. */
  onMove: (step: Step) => void;
};
export default function StepTrack(props: StepTrackProps): ReactNode;
```

- `AssistantBlockProps` must gain these two, and the page must hand them to each block:

```tsx
  /** The step the knob stands on: the one being sent while a move is being answered, and the assistant's own otherwise. */
  step: Step;
  /** Called once, when the knob is let go on another step than `step`. */
  onMoveStep: (step: Step) => void;
```

- The stops must read "Read", "Make", "Change" and "Delete". The track must be filled from its start to the knob, and each stop up to the knob drawn in ink with its word in ink, each one past it in `--color-line` with its word in `--color-aside`.
- Beneath, one sentence must say what the knob's place allows: "Reads your decks and cards.", "Reads your decks and cards, and makes new ones.", "Reads, makes and changes your decks and cards." or "Reads, makes, changes and deletes your decks and cards.". The fill, the words and the sentence must follow the knob while it is dragged.
- A drag must send one `PATCH`, when the knob is let go, and none when it is let go where it started. A press on the track and an arrow key must each move the knob and send its step the same way.
- Once let go, the knob must stay where it is until the list has been read again, and must never jump back in between. Two moves made one after the other must leave the row and the knob on the second. When a move fails, the knob must go back to the assistant's step and the sentence for the failure must show in its block, worded as T2 words one.
- A screen reader must hear the knob by the assistant's name, and its place as the stop's word, never as a number.
- The Where column of the vocabulary's row "How far a connected AI assistant may go" must read `Settings, under "AI assistants", on each assistant` in place of `Not shown yet`, and its Code column must gain `` `StepTrack` ``.
- Moving a step must move no block, and must leave every other assistant's knob as it is.

Guidance: Radix's `onValueChange` follows a drag and `onValueCommit` fires when it ends. The page can draw the knob from the pending mutation's step while there is one, and await the list's invalidation inside the mutation, so it stays pending until the fresh step is there; TanStack Query's mutation `scope` keeps one assistant's moves in order. `aria-valuetext` on the thumb gives the spoken word. jsdom has no pointer capture and no layout, so the tests can drive the knob by keys, `frontend/src/test/setup.ts` giving what Radix asks of the browser.

**Out of scope**

- Anything else drawings 55, 59 and 65 show: T2 builds it, or leaves it out by name.
- A Save button, or a question before "Delete": never; PDR 095 has the user asked nothing.
- The spoken name "What it may do" that the drawings give the knob: never; no decision gives those words.
- A step moved by anything but the user: never.
- Four cells, four rows or a list of steps: never.

**Done when**

- In `frontend/src/components/settings/StepTrack.test.tsx`, cases pass that assert, for each of the four steps, the sentence, the spoken word and which stops are filled; and that an arrow key calls `onMove` once with the next step.
- In `frontend/src/pages/SettingsPage.test.tsx`, cases pass that assert: a move sends one `PATCH` with the step and the knob shows it before and after the list is read again; two moves leave the second; and a 500 puts the knob back and shows its sentence in that assistant's block alone.
- In headless Chromium against localhost:5173, as a user, at 390 by 844 and at 1440 by 900, on assistants made for the check and never on one the engineer connected: a drag of the knob from "Make" to "Delete" with the mouse sends exactly one `PATCH`, when the button is released, and no other request but `GET`; the sentence follows the knob during the drag; after a reload the knob stands on "Delete"; and at a 24px root nothing scrolls sideways and no two of the four words overlap. The builder saves a screenshot of the page at 390 by 844 with one assistant on "Make" and one on "Delete" and names its path in the Debrief, which says that a drag by touch is unchecked. As a guest, at both sizes, the page shows no knob.

**Debrief**

- `npx vitest run src/components/settings/StepTrack.test.tsx` passes its 10 cases: each of the four steps with its sentence, its spoken word, its filled stops and the colour of its words; one `onMove` for each of three keys, and none for a key at the track's end; and a drag, with one `onMove` at its release, none where it is let go at its start, and none where the browser takes it over.
- `npx vitest run src/pages/SettingsPage.test.tsx` passes its 11 cases, which hold every one the line names. Each place the knob is drawn on is recorded, so a jump back for a moment fails the case. Cases beyond the line: a drag, the list failing to load after a move, and a failed "Disconnect" whose sentence goes at the next move. With any one part of the page's or the track's handling of a move taken out, a case fails.
- In headless Chromium, as a user, at both sizes, on an assistant made for the check: a drag by mouse from "Make" to "Delete" sent nothing until the release, then one `PATCH` and one `GET`. The word, the fill and the sentence followed at "Change" and at "Delete", and the knob was drawn on those two places and no other. After a reload it stood on "Delete". A drag let go where it started sent nothing. A press on the track sent one `PATCH`, and so did each of two keys.
- At a 24px root nothing scrolls sideways and no two words overlap. "Change" and "Delete" are the closest, 5px apart at 390 by 844.
- As a guest, at both sizes, the page shows no knob.
- At 390 by 844 the track, its fill, its stops, the knob, the four words and the sentence stand where drawings 55 and 59 have them, to a tenth of a pixel.
- Screenshot at 390 by 844, with one assistant on "Make" and one on "Delete": `/tmp/claude-1000/s/134521845417/scratchpad/knob-page-390.png`.
- Unchecked: a drag by touch. The track is set so that a swipe up or down that starts on it scrolls the page and moves no step, which is unchecked too.
- `npx vitest run` over the whole frontend prints `829 passed`, and `npm run lint` and `npm run build` are clean.
- Departure: the page does not wait for the list inside the mutation. It writes the step the server took into the list, then reads the list again. Waiting would hold a second move back for as long as a list that will not load is retried, and would put the knob back on the old step when that read failed.
- Choices the file left open: every block keeps room for the longest sentence, so a move to "Read", whose sentence is one line on a phone, moves no block below it. The sentence for a failure goes as soon as the next press on that assistant is made, whichever of the two it is. The package is `@radix-ui/react-slider` 1.4.7 and not the newest, 1.6.4, since 1.4.7 shares every helper package with the dialog and the popover Flashy has.
- To know: the assistants "Check on Make" and "Check on Delete" stay in the dev database beside T2's. The Claude Code the engineer connected was left on "Make".
- To read: `ConnectedAssistant` in `frontend/src/pages/SettingsPage.tsx`, its `drawNow` and its `listedStep`. Each closes a moment in which the knob would be drawn on the step it left: one right after the release, one right after the server's answer.

### T4 — What connecting an assistant lets out, on Privacy

**Status**

- [x]

**Goal**

The Privacy page says, under a heading of its own, what connecting an AI assistant lets out of Flashy and how to end it.

**Dependencies**

- T1: `PATCH` and `DELETE /api/assistants/{assistant_id}`, which its last check goes through.
- T2: `docs/vocabulary.md`, which it shares, and the page "Settings", which the words name.
- T3: the knob, which its last check moves, and `docs/vocabulary.md`, which it shares.

**Files**

- `frontend/src/pages/PrivacyPage.tsx`
- `frontend/src/pages/PrivacyPage.test.tsx`
- `docs/vocabulary.md`

**Details**

- Drawing 17 is a constraint on the section "AI assistants" alone: its heading, its words and its place, directly above "Who else has it".
- The section must hold the heading "AI assistants" over "An AI assistant reaches your decks and cards only if you connect it, and only as far as you let it. What it reads goes to the company that runs it. What it does in Flashy counts as done by you. You can disconnect it in Settings at any time.", drawn as the page's other sections are.
- The vocabulary's row "What Flashy keeps about a person" must gain, in its User reads column, between the words of "What Flashy keeps" and `"Who else has it"`, the heading and the words above, each in its quotes.
- The first sentence under "Who else has it" must read "Flashy sells nothing, shares nothing you don't share yourself, and has no ads or tracking.", in the page, in the vocabulary's row and in `PARTS`, since an assistant the user connects is something they share.
- `PARTS` in `PrivacyPage.test.tsx` must hold the section in its place.

**Out of scope**

- The switch between "About" and "Privacy" at the top of drawing 17, its section "Sharing a deck", and its other words for "Signing in", "What Flashy keeps" and "Deleting it": a later cycle.
- Drawing 17's "[your name]" and "[your address]", and its curly quotes and apostrophes: never; the page's own stand.
- A link to Settings inside the sentence: never here; no words call for one.

**Done when**

- The case of `PrivacyPage.test.tsx` that shows each heading over its words in order passes with the section in its place and the new sentence under "Who else has it".
- In headless Chromium against localhost:5173, as a user and as a guest, at 390 by 844 and at 1440 by 900, `/privacy` shows the heading "AI assistants" below "What Flashy keeps" and above "Who else has it".
- On the dev servers as the user, in headless Chromium beside a script, kept in the scratchpad, that holds the assistants' server in its own process, on the dev database and a free port, with `ASSISTANTS_URL` naming that port and `read_proof` and `read_client` replaced so that one made-up proof is that user's and its client has a name none of their assistants has: a first call of `list_decks` connects an assistant, which Settings, opened from the menu, then lists; its knob is moved to "Read", and a call of `make_deck` with the same proof gives `step_too_low`; "Disconnect" takes the assistant off the page, and the same proof then gets 401. The Debrief says that the same with Claude Code waits for the engineer.

**Debrief**

- `npx vitest run src/pages/PrivacyPage.test.tsx` prints `3 passed`. Its case that shows each heading over its words in order holds the section between "What Flashy keeps" and "Who else has it", and the new sentence under the latter.
- In headless Chromium, as a user and as a guest, at 390 by 844 and at 1440 by 900, `/privacy` shows "AI assistants" below "What Flashy keeps" and above "Who else has it", its heading and words in the sizes, weights and colour drawing 17 gives them, and nothing scrolls sideways.
- On the dev servers as the user, beside the script on port 8765: Settings, opened from the menu, did not list "Check of Settings"; a first call of `list_decks` gave the user's decks; Settings, opened from the menu again, listed it first, on "Make". Its knob was dragged to "Read", and `make_deck` with the same proof gave `{"code": "step_too_low", "needed": "make", "held": "read"}` and made no deck. "Disconnect" took it off the page, and the same proof then got 401. The same with Claude Code waits for the engineer.
- The check left one made-up proof in the dev database, kept with no assistant, for the client `check_066_t4`.
- `npx vitest run` over the whole frontend prints `829 passed`, and `npm run lint` and `npm run build` are clean.
- No departure from guidance; the Details hold none.

### T5 — A disconnected assistant approved again

**Status**

- [x]

**Goal**

"Disconnect" hands the assistant's kept proofs back to Clerk, and an assistant approved again afterwards is connected again.

**Dependencies**

- T1: `DELETE /api/assistants/{assistant_id}`.
- T4: the page as the cycle leaves it, which the last check goes through.

**Files**

- `app/services/assistant.py`
- `app/database_ops/assistant_token.py`
- `app/routers/api/assistant.py`
- `tests/conftest.py`
- `tests/api_tests/test_assistant_admission.py`
- `tests/api_tests/test_assistant_routes.py`
- `tests/api_tests/test_assistants_server.py`

**Details**

- `app/services/assistant.py` must gain this (ADR 149):

```python
def hand_back_proofs(db: Session, user_id: uuid.UUID, client_id: str) -> bool:
    """Hands back to Clerk every proof kept for the user and client id that has no assistant,
    deletes each one Clerk confirms ended, and answers whether none is left."""
```

- A proof is confirmed ended only when `end_approval` answers True. On any other answer, a 404 included, it must stay kept. Each deletion must be committed as it is confirmed, so a stop loses nothing already done. When `read_client` raises ClerkUnavailable, nothing is handed back and the answer is False.
- `DELETE` must answer as soon as the row is gone, and hand the proofs back after the response is sent, in a session of its own, once for each client id the assistant's proofs bore. A failure there must change nothing the user sees.
- Where `admit` finds a kept proof with no assistant, it must call `hand_back_proofs`, and answer None while any is left. Once none is, it must ask Clerk about the calling proof again, answer None if it is no longer good, and otherwise go on as with any other call.
- The hand-back after a response must open its session on the test engine in tests, through the `client` fixture of `tests/conftest.py`. Every case of `test_assistant_routes.py`, `test_assistant_admission.py` and `test_assistants_server.py`, those T1 and cycle 065 wrote included, must have `read_client` and `end_approval` replaced, so that no test reaches Clerk. Where an earlier case asserts that a proof with no assistant stands, or refuses its call, the replaced `end_approval` must answer False, and the case's assertions must stay as they are.

**Out of scope**

- A 404 taken as an ending: an unsettled decision.
- A sentence telling the user that Clerk has not confirmed: never; nothing in Flashy waits for it.

**Done when**

- In `tests/api_tests/test_assistant_routes.py`, with Clerk's calls replaced, cases pass that assert: `DELETE` hands back each of three proofs and leaves none; with Clerk unavailable it still answers 204 and leaves all three with no assistant.
- In `tests/api_tests/test_assistant_admission.py`, cases pass that assert: with every proof confirmed, a new approval makes an assistant on `make`; with one answered 404, the call is refused and that proof alone stays; a proof of the ended approval is refused; and proofs left by a failed hand-back are handed back at the next call.
- On the dev servers as the user, with the script T4's last check describes, which now also has `end_approval` answer True and `read_proof` refuse a proof once it has been handed back: an assistant is connected, then taken off the page by "Disconnect"; its proof gets 401; and a new proof of the same client connects it again, on "Make". The dev API's own hand-back asks the real Clerk about a made-up client and leaves the proof kept, so it is the script's `admit` that hands it back. The Debrief says that the same with Clerk and Claude Code waits for the engineer.

**Debrief**

- `uv run pytest tests/api_tests/test_assistant_routes.py -q` prints `14 passed`. `DELETE` hands back each of an assistant's three proofs, of two clients, and leaves none, and another assistant's proof stays. With Clerk unavailable it answers 204, and all three stay with no assistant. A further case holds that Clerk is asked only once the response has been sent.
- `uv run pytest tests/api_tests/test_assistant_admission.py -q` prints `51 passed`. With every proof confirmed, a new approval makes an assistant on `make`, the one before it having stood on `delete`. With one answered 404, the call is refused and that proof alone stays. A proof of the ended approval is refused, kept or refreshed since. Proofs a failed hand-back left are handed back at the next call. Further cases hold an assistant connected and disconnected again during the call, a proof another call handed back meanwhile, and a stop between two proofs.
- `uv run pytest tests/api_tests/test_assistants_server.py -q` prints `43 passed`. In all three files Clerk's calls are replaced for every case, and the assertions of the earlier cases stand as they were.
- On the dev servers as the user, beside the script: a first proof connected "Check of approving again" on "Make", and its knob was moved to "Delete". "Disconnect" was answered in 26 ms and took it off the page. The dev API's own hand-back asked the real Clerk about the made-up client and left the proof kept with no assistant. The proof then got 401, the script's `admit` having handed it back, and none was kept. A second proof of the same client connected it again, on "Make". The same with Clerk and Claude Code waits for the engineer.
- The check left "Check of approving again" and its made-up proof in the dev database.
- The full `uv run pytest` prints `609 passed` and one failure, `test_every_cited_record_is_active`, as at T1: cycle 068 changes the file it names. `npm run gen:api` left `frontend/src/api/` unchanged.
- No departure from guidance; the Details hold none.
