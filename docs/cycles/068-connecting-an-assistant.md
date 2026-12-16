# 068 — Connecting an assistant

Waits for: 065, its `settings.assistants_url`, its `read_proof` and `read_client`, its server at `/mcp` with the tool `list_decks`, and the vocabulary's row "Connecting an AI assistant", which holds every word of the sheet; 066, its `SettingsPage`, its `frontend/src/api/assistant.ts`, its query key `['assistants']`, its `AssistantsRead`, and `docs/vocabulary.md`, which it shares.

Canvas: https://claude.ai/artifact/2kceqCuV2VX3KDfY9S4PJM

## Goal

Outcome: A person finds in Settings how to connect an AI assistant, and a guest sees the same, greyed.

Scope: The cycle covers the button "Connect an assistant" on Settings and the sheet it opens, with Flashy's address, "Copy", the two steps and the links to Claude's and ChatGPT's own help pages; the sheet closing by itself when an assistant connects; the guard every control asks before it does what only a user can, under the name `useUserGuard`; the sheet greyed for a guest; the dimmed screen opening over a sheet; and the vocabulary's row for telling a guest to log in. It leaves out the server an assistant is given the address of, which cycle 065 builds, the list of assistants, which cycle 066 builds, and which of an assistant's plans can add a service, of which Flashy says nothing.

Judgement: On the dev servers, with `DEV_AUTH_USER_ID` and `VITE_DEV_AUTH` commented out as AGENTS.md switches them, so that Flashy shows the library of the account logged in, at 390 by 844 and at 1440 by 900, logged in with an account that has no assistant connected, the engineer opens Settings and finds "Connect an assistant" beneath "Let an AI assistant build decks with you.", as drawing 63's first screen draws it. They press it, read the sheet as drawings 63 and 64 draw it, press "Copy", see "Copied ✓" for a moment, and paste the address into Claude Code. Each link opens the maker's own help page on adding a service by its address, in a tab of its own. They approve, ask Claude Code for their decks, and come back to Flashy: within five seconds of that first request the sheet has closed and Settings lists the assistant. Logged out, the sheet opens greyed; a press on the address, "Copy", "Claude" or "ChatGPT" dims the screen but for the banner and "Log in", one press anywhere brings the sheet back as it was, and "Log in" there opens the log-in dialog with the sheet gone.

## Records

- PDR 097: An assistant connected by approving it
- PDR 098: A dimmed screen telling guests to log in
- PDR 099: Header actions and each list's own add button
- ADR 151: One user guard dimming a guest's screen

## Tasks

### T1 — One guard for what only a user can do

**Status**

- [x]

**Goal**

Every control that does what only a user can asks `useUserGuard`, and everything inside the shell, each sheet included, can tell whether the screen is dimmed for a guest.

**Dependencies**

None.

**Files**

- `frontend/src/lib/viewer.ts`
- `frontend/src/lib/viewer.test.tsx`
- `frontend/src/components/shell/AppShell.tsx`
- `frontend/src/components/shell/AppShell.test.tsx`
- `frontend/src/components/library/CardStandaloneForm.tsx`
- `frontend/src/components/library/CardStandaloneForm.test.tsx`
- `frontend/src/components/library/DeckEditor.tsx`
- `frontend/src/components/library/DeckEditor.test.tsx`
- `frontend/src/components/run/RerunButton.tsx`
- `frontend/src/components/run/RerunButton.test.tsx`
- `frontend/src/components/run/RunBreakdown.tsx`
- `frontend/src/components/run/RunBreakdown.test.tsx`
- `frontend/src/pages/DeckBoardPage.tsx`
- `frontend/src/pages/DeckBoardPage.test.tsx`
- `frontend/src/pages/HomePage.tsx`
- `frontend/src/pages/HomePage.test.tsx`
- `frontend/src/pages/PracticeCreatePage.tsx`
- `frontend/src/pages/PracticeCreatePage.test.tsx`
- `frontend/src/pages/PracticeDetailsPage.tsx`
- `frontend/src/pages/PracticeDetailsPage.test.tsx`
- `frontend/src/pages/PracticeEditPage.tsx`
- `frontend/src/pages/PracticeEditPage.test.tsx`
- `frontend/src/pages/RunPage.tsx`
- `frontend/src/pages/RunPage.test.tsx`
- `docs/vocabulary.md`

**Details**

- `frontend/src/lib/viewer.ts` must hold, in place of `useWriteGuard` and today's `GuestScrimContext` (ADR 151):

```ts
type GuestScrimState = {
  /** Whether the screen is dimmed for a guest. */
  dimmed: boolean;
  /** Dims it. */
  dimScreen: () => void;
  /** "Log in" in the top bar, so a sheet can tell a press on it from any other outside the sheet. */
  logIn: RefObject<HTMLElement | null>;
};

/** The screen dimmed for a guest. `AppShell` provides it; outside the shell `dimmed` is false,
 * `dimScreen` does nothing and `logIn` is empty. */
export const GuestScrimContext: Context<GuestScrimState>;

/** For a control that does what only a user can, whether or not it writes. The function it returns
 * runs `act` while `useViewer()` answers `user`; otherwise it dims the screen for a guest and runs
 * nothing. */
export function useUserGuard(): (act: () => void) => void;
```

- No name, comment or test title under `frontend/src` may keep `useWriteGuard` or call the guard a write guard.
- `AppShell` must provide the context to everything it renders, its own sheets and menu included, and not to the page alone.
- Every control that asks the guard today must still ask it, no other may, and a guest and a user must meet every one exactly as they do now.
- The vocabulary's row "Telling a guest to log in" must read, in its Where column, `Over every page, after a guest presses something only a user can do`, and, in its Code column, `` `GuestScrim`; `useUserGuard` ``.

**Out of scope**

- `BottomSheet` and `GuestScrim` reading the context: T3.
- `useWriteGuard` kept as a second name: never; ADR 151 rejects it.

**Done when**

- `grep -rnic "writeguard\|write guard" frontend/src docs/vocabulary.md | grep -vc ":0$"` prints `0`.
- In `frontend/src/lib/viewer.test.tsx`, a case passes that asserts that the guard runs the act for a user, and for a guest dims the screen and runs nothing.
- In `frontend/src/components/shell/AppShell.test.tsx`, the case on the guest's dimmed screen passes, and asserts that a child of the shell reads `dimmed` true while the screen is dimmed and false once it is brought back.
- In headless Chromium against localhost:5173, at 390 by 844 and at 1440 by 900: as a guest, a press on "Start run" on the page of a practice with no active run dims the screen and a press anywhere brings it back; as a user, a press on "End run" on an active run's page asks "End this run?", and "Cancel" closes it. Neither sends an `/api` request but `GET`.

**Debrief**

- `grep -rnic "writeguard\|write guard" frontend/src docs/vocabulary.md | grep -vc ":0$"` prints `0`.
- `frontend/src/lib/viewer.test.tsx` passes, its case "runs the act for a user, and for a guest dims the screen and runs nothing" among them.
- `frontend/src/components/shell/AppShell.test.tsx` passes: in the case on the guest's dimmed screen, the page beneath the shell reads `dimmed` false, true once the screen dims, and false again once "Log in" has brought it back.
- In headless Chromium against localhost:5173, at 390 by 844 and at 1440 by 900. As a guest, "Start run" on the page of "French from English", which has no active run, dimmed the screen. A press on the dimming over "Start run" brought it back at the same address, and so did Escape after a second press. As a user, "End run" on an active run's page asked "End this run?", and "Cancel" closed it. Every `/api` request was a `GET`, and the console showed no error. The menu still opened and closed on Escape.
- The guard is asked by the same lines of the same ten files as before, compared with the commit before this task.
- `npx vitest run` over the whole frontend prints `829 passed`, and `npm run lint` and `npm run build` are clean.
- The servers were switched between guest and user by the two variables in their own processes' environment, and neither `.env` nor `frontend/.env` was edited.
- No departure from guidance; the Details hold none.

Close calls:

- [ ] No test fails if `AppShell` again gives the context to the page alone: nothing in its sheets or menu reads it until T3, whose `BottomSheet` does. The provider now stands outermost in what `AppShell` returns. Read `AppShell` in `frontend/src/components/shell/AppShell.tsx`.

### T2 — The sheet that shows how to connect

**Status**

- [x]

**Goal**

"Connect an assistant" on Settings opens a sheet with Flashy's address, a button that copies it, the two steps and a link to each named assistant's help page, and the sheet closes by itself when an assistant connects.

**Dependencies**

- T1: `docs/vocabulary.md`, which it shares.

**Files**

- `frontend/src/components/settings/ConnectSheet.tsx` (new)
- `frontend/src/components/settings/ConnectSheet.test.tsx` (new)
- `frontend/src/pages/SettingsPage.tsx`
- `frontend/src/pages/SettingsPage.test.tsx`
- `docs/vocabulary.md`

**Details**

- The Where column of the vocabulary's row "Connecting an AI assistant" must read `the sheet "Connect an assistant" opens, over Settings` in place of `Not shown yet`, and its Code column must gain `` `ConnectSheet` ``. The words of the button on Settings stand in the row "A connected AI assistant" already, and that row stays. A guest's greyed sheet changes neither row.
- Drawings 63 and 64 are a constraint: 63's first and fourth screens for the button's place and look, with no assistant and with one; its second and third screens and 64 for the sheet.
- "Connect an assistant" must be a full-width white block with a "+" before its words, beneath the list, and must stand there whether the list is empty, full, loading or failed to load (PDR 099). With no assistant, nothing may stand between it and "Let an AI assistant build decks with you.".
- The sheet must be a `BottomSheet`, and a press on the button must open it:

```tsx
type ConnectSheetProps = {
  open: boolean;
  onClose: () => void;
  triggerRef: RefObject<HTMLButtonElement | null>;
  /** Flashy's address, from `AssistantsRead`; undefined until it has loaded. */
  address: string | undefined;
};
export default function ConnectSheet(props: ConnectSheetProps): ReactNode;
```

- The sheet must hold, in order: its heading "Connect an assistant"; the address in a pale box that cannot be changed, beside a yellow "Copy"; the numbered steps "In the AI assistant of your choice, add Flashy with this address." and "Log in to Flashy and approve."; and "Where to add it:", followed on the same line by "Claude" then "ChatGPT", each a white pill with an arrow pointing up and right, as drawings 63 and 64 draw them.
- An address wider than its box must wrap onto further lines, broken anywhere, with the box as tall as its lines, so the whole address stays in view; "Copy" must move beneath the box when there is no room beside it. The line "Where to add it:" and its two links must wrap onto further lines the same way. At a 16px root, where they fit, they stand as drawings 63 and 64 draw them.
- The address must come from `GET /api/assistants` and from nowhere else. Until it has loaded, its box must be empty and a press on "Copy" must do nothing.
- A press on "Copy" must copy the address, and the button must read "Copied ✓" for as long as `DeckEditor` shows "Saved ✓", then "Copy" again. Where the browser refuses the copy or has no clipboard to give, the button must keep reading "Copy" and the address must be selected in its box, so the user can copy it by hand.
- "Claude" must open `https://support.claude.com/en/articles/11175166` and "ChatGPT" `https://help.openai.com/en/articles/12584461`, each in a new tab with `rel="noreferrer"`, with the sheet left open beneath. The two must stand in one list in `ConnectSheet.tsx`. The builder must open both: where one does not lead to that maker's own page on adding a service by its address, the builder must take the maker's page that does and name it in the Debrief.
- While the sheet is open the page must read `['assistants']` again every five seconds, beside the read on the window's focus, and must stop when it closes. The sheet must close when the list holds an assistant it did not hold when the sheet opened; when the list had not loaded by then, the first answer after it is what later ones are compared with. A failed read must leave the sheet open with nothing said on it.
- Once the sheet has closed by itself, the assistant must be on the page with nothing more to press and nothing said.

**Out of scope**

- The sheet greyed for a guest: T3. Until then a guest's sheet works as a user's.
- The choice of language in drawings 63 and 64: a later cycle; the page around the button and behind the sheet stays as cycle 066 leaves it.
- The dimming behind the sheet as drawings 63 and 64 shade it: never; `BottomSheet`'s own stands.
- Which plans can add a service, or the menus of an assistant, on the sheet: never.
- Any assistant named but Claude and ChatGPT: never here.
- A sentence saying that an assistant has connected, or a push from the server: never.

**Done when**

- In `frontend/src/components/settings/ConnectSheet.test.tsx`, cases pass that assert: the sheet's words in order; the address in a read-only box; "Copy" writes the address to the clipboard, reads "Copied ✓" and then "Copy" again; a refused copy leaves "Copy" and the address selected; and each link's address, its new tab and its `rel`.
- In `frontend/src/pages/SettingsPage.test.tsx`, cases pass that assert: the button stands with no assistant, with one, while the list loads and when it will not load; with the sheet open, a list read again with a new assistant closes it and shows the assistant, one with the same assistants leaves it open, and one that lost an assistant leaves it open; and no read follows on the interval once the sheet is closed.
- In headless Chromium against localhost:5173, as a user, at 390 by 844 and at 1440 by 900: the sheet opens over Settings as drawing 63 draws it; "Copy" puts on the clipboard the `assistants_url` the API answers; a row for the user put into `assistant` by hand, under a name none of their assistants has, closes the sheet within five seconds and shows the assistant first; and at a 24px root nothing in the sheet scrolls sideways, the address's box included, and the whole address is in view. As a guest, at both sizes, the sheet opens with the same words. The builder saves a screenshot of the sheet at 390 by 844 and names its path in the Debrief.

**Debrief**

- `npx vitest run src/components/settings/ConnectSheet.test.tsx` prints `8 passed`, and holds every case its line names. Further cases: a browser with no clipboard, the address not loaded yet, and a sheet opened again reading "Copy".
- `npx vitest run src/pages/SettingsPage.test.tsx` prints `18 passed`, and its cases on connecting an assistant hold every one its line names. Further cases: a list that had not loaded when the sheet opened, and a sheet opened a second time. The earlier cases' assertions stand, and one title now names the button. With any one of eleven parts of the two files taken out or altered, a case fails.
- In headless Chromium, as a user, at both sizes: "Copy" put `http://localhost:8000/mcp` on the clipboard, the `assistants_url` the API answers. A row put into `assistant` by hand closed the sheet within 2.3 seconds and stood first in the list, and nothing read the list on the interval in the 7 seconds after. At a 24px root nothing scrolled sideways and the whole address was in view, with that address and with one of 49 characters. As a guest, at both sizes, the sheet opened with the same words. Every `/api` request was a `GET`.
- At 390 by 844 the sheet, its heading, the box, "Copy", both steps, both links and their arrow stand where drawings 63 and 64 have them, to a tenth of a pixel, with "Copy" and with "Copied ✓". With no assistant, the button stands 20px beneath "Let an AI assistant build decks with you.", in the size drawing 63 gives it.
- Screenshot of the sheet at 390 by 844: `/tmp/claude-1000/s/952407263650/scratchpad/check/sheet-user-390.png`.
- Both links lead to the maker's own page on adding a service by its address, "Get started with custom connectors using remote MCP" and "Connecting custom MCP servers in ChatGPT", so neither address changed. A press on each opened a tab of its own with the sheet left open.
- `npx vitest run` over the whole frontend prints `844 passed`, and `npm run lint` and `npm run build` are clean.
- No departure from guidance; the Details hold none.
- The assistants "Check of connecting 390" and "Check of connecting 1440" stay in the dev database, under the user `DEV_AUTH_USER_ID` names.
- For T3: the sheet opens with "Copy" focused by `autoFocus`, since Radix would focus the address, the first control, and the browser would outline it. A guest's `ReadOnlyButton` takes no `autoFocus`, so a guest's sheet needs its own answer. `HowToConnect` in `ConnectSheet.tsx` holds everything under the heading.

Close calls:

- [ ] With several assistants on a phone, the new one can stand out of view once the sheet has closed: it comes first in the list, the button is last, and the page stays where the button was pressed. It was so with the six on the dev user. Scrolling to it would move the page by itself, which the Details do not ask. Read `SettingsPage` in `frontend/src/pages/SettingsPage.tsx`.
- [ ] While the browser tab is hidden, the list is not read every five seconds: TanStack Query stops its interval there, and the read on the window's focus takes over the moment the user comes back. Read `refetchInterval` in `SettingsPage`.
- [ ] The address breaks at a hyphen or a slash where it can, and within a word only where it must, since `nameWrap.test.ts` forbids `break-all` in every component. Read `ADDRESS_TEXT_CLASS` in `frontend/src/components/settings/ConnectSheet.tsx`.
- [ ] A screen reader hears the address's box named by the first step's sentence, since the vocabulary gives the box no word of its own. Read `HowToConnect` in `ConnectSheet.tsx`.

### T3 — The sheet for a guest

**Status**

- [x]

**Goal**

A guest opens the sheet greyed, a press on any greyed control in it dims the screen over it, and one press or Escape brings the sheet back as it was.

**Dependencies**

- T1: `useUserGuard`, and `GuestScrimContext`'s `dimmed` and `logIn`.
- T2: `ConnectSheet`.

**Files**

- `frontend/src/components/settings/ConnectSheet.tsx`
- `frontend/src/components/settings/ConnectSheet.test.tsx`
- `frontend/src/components/ui/BottomSheet.tsx`
- `frontend/src/components/ui/BottomSheet.test.tsx` (new)
- `frontend/src/components/ui/Scrim.tsx`
- `frontend/src/components/shell/GuestScrim.tsx`
- `frontend/src/components/shell/GuestScrim.test.tsx`
- `frontend/src/components/shell/AppShell.tsx`
- `frontend/src/components/shell/AppShell.test.tsx`

**Details**

- Opening the sheet must not be guarded: it only shows something (ADR 151). For a guest the sheet must hold the same words in the same places, with the address, "Copy" and both links greyed, none of them `disabled`: the address `readOnly` with its words in `--color-aside`, and "Copy", "Claude" and "ChatGPT" each a `ReadOnlyButton`, the last two therefore buttons with no address to open. A press on any of the four, by pointer or by Enter or Space, must dim the screen through `useUserGuard`, copy nothing and open no page. A press on the sheet's words must do nothing, as on a guest's form.
- While the screen is dimmed over a sheet, the dimming must cover the sheet and the page alike, with the guest's banner and "Log in" alone lit, and a press on the dimming must reach nothing beneath it, the sheet's own controls included.
- While the screen is dimmed, every `BottomSheet` must ignore a press outside it and Escape (ADR 151). One press anywhere but on "Log in", or one Escape, must close the dimmed screen alone and leave the sheet open as it was; the next one must close the sheet as it does today.
- A press on "Log in" on the dimmed screen must close the dimmed screen and the sheet and open Clerk's dialog, with the one press, and Clerk's dialog must take typing.
- A sheet opened by a user, and one opened by a guest with the screen not dimmed, must close on a press outside it and on Escape exactly as they do today. So must the menu and a confirm, which are no `BottomSheet`.
- `GuestScrim`'s comment must cite what holds now and no longer ADR 134, which ADR 151 replaces; its code must follow ADR 151.

Guidance: a modal Radix dialog sets `pointer-events: none` on `body` while it is open, which the scrim and the header inherit, so a press on the dimming falls through to the sheet unless the scrim takes presses itself, and "Log in" takes none unless `GuestScrim` gives it back while it is open. `BottomSheet` can prevent `onInteractOutside` and `onEscapeKeyDown` while `dimmed` is true. Radix hears Escape before the document's own listeners, but answers a press by touch only at the click that follows it, by when the dimmed screen has closed and `dimmed` is false again: the sheet has to know whether the screen was dimmed when the press began. A press whose target lies in the context's `logIn` can be let through to the sheet's own closing.

**Out of scope**

- The sheet working for a guest, or the dimming at the press that opens it: never.
- A press on the handle `BottomSheet` draws, or on its padding, dimming the screen: never; it does nothing, as today.
- A sentence on the greyed sheet: never; PDR 098 gives none.
- A Radix dialog that is no `BottomSheet` under the dimmed screen: never here; ADR 151 accepts it.
- Reading the list every five seconds for a guest: it stands, as a user's does.

**Done when**

- In `frontend/src/components/settings/ConnectSheet.test.tsx`, a case passes that asserts for a guest that each of the four is greyed and not `disabled`, and that a press on each and Enter on each dim the screen, write nothing to the clipboard and open nothing, and that a press on the first step dims nothing.
- In `frontend/src/components/ui/BottomSheet.test.tsx`, cases pass that assert: while dimmed, a pointerdown outside and Escape leave the sheet open; a press by touch that begins while dimmed leaves it open at its click; and while not dimmed each closes it.
- `grep -c "ADR 134" frontend/src/components/shell/GuestScrim.tsx` prints `0`.
- In headless Chromium against localhost:5173, as a guest, at 390 by 844 and at 1440 by 900: Settings' button opens the sheet greyed; a press on "Copy" dims the window, and `document.elementFromPoint` is the banner at its centre, "Log in" at its centre, and the scrim at the centres of "Copy" and of the sheet's heading; a press on the scrim over "Claude" closes the scrim, opens no tab and leaves the sheet; Escape after a second press on "Copy" does the same; Escape once more closes the sheet; and, with the screen dimmed over the sheet again, a press on "Log in" leaves no scrim and no sheet, and Clerk's dialog takes typed letters in its email box. No `/api` request with a method other than `GET` is sent. The builder saves a screenshot of the greyed sheet and of the screen dimmed over it at 390 by 844 and names their paths in the Debrief, which says that a press by touch is unchecked in a browser.
- In headless Chromium as a user, at both sizes, the sheet "New" and "Connect an assistant" each close on a press outside and on Escape. The account sheet opens only for an account logged in to Clerk, which a browser check is not: the cases of `BottomSheet.test.tsx` stand for it.
- With the sheet open in headless Chromium as that user, a call of `list_decks` to a script, kept in the scratchpad, that holds the assistants' server in its own process, on the dev database and a free port, with `ASSISTANTS_URL` naming that port and `read_proof` and `read_client` replaced so that a made-up proof is that user's and its client has a name none of their assistants has, connects an assistant, and the sheet closes within five seconds of it. The Debrief says that the approval itself and Claude Code's first request wait for the engineer.

**Debrief**

- `npx vitest run src/components/settings/ConnectSheet.test.tsx` prints `9 passed`. Its case for a guest holds everything its line names, and Space on each control too.
- `npx vitest run src/components/ui/BottomSheet.test.tsx` prints `8 passed`, and holds every case its line names. Further cases: a press by mouse that begins while dimmed, a press on "Log in", and a press on what the sheet holds.
- `grep -c "ADR 134" frontend/src/components/shell/GuestScrim.tsx` prints `0`, and `test_every_cited_record_is_active`, which failed since cycle 065, passes.
- In headless Chromium as a guest, at both sizes, everything its line names held: what lies at each of the four centres, the press over "Claude", the two presses of Escape, and "Log in", after which neither scrim nor sheet was left and Clerk's email box took "abc". So did a press on the banner, on the page above the sheet, and Enter and Space on the greyed controls. No tab opened, and every `/api` request was a `GET`. A press by touch is unchecked in a browser.
- Screenshots at 390 by 844: the greyed sheet in `/tmp/claude-1000/s/952407263650/scratchpad/check/guest-sheet-390.png`, and the screen dimmed over it in `/tmp/claude-1000/s/952407263650/scratchpad/check/guest-sheet-dimmed-390.png`.
- In headless Chromium as a user, at both sizes, "New" and "Connect an assistant" each closed on a press outside and on Escape. The cases of `BottomSheet.test.tsx` stand for the account sheet.
- With the sheet open, a call of `list_decks` to the scratchpad's server connected an assistant, and the sheet closed 4.8 seconds after it, at both sizes, with the assistant first in the list. The approval itself and Claude Code's first request wait for the engineer.
- With any one of eleven parts of the five files taken out or altered, or with the context given to the page alone, a case fails. The last is the close call of T1: the new case in `AppShell.test.tsx` dims the screen over the shell's own sheet "New".
- `npx vitest run` over the whole frontend prints `855 passed`, and `npm run lint` and `npm run build` are clean.
- Departure: on "Log in" the sheet closes itself as the press begins, and is not left to Radix's own closing. The installed Radix answers every press outside at its click, by mouse as by touch, and until then the open dialog would keep that click from "Log in".
- Departure: the sheet prevents `onPointerDownOutside` and not `onInteractOutside`, since Radix already ignores focus moving out of a modal dialog.
- The assistants "Check of the sheet 390" and "Check of the sheet 1440", each with a made-up proof, stay in the dev database, under the user `DEV_AUTH_USER_ID` names.

Close calls:

- [ ] The cycle's judgement on the dev servers: only the engineer can approve Claude Code in a browser and log in with an account that has no assistant.
- [ ] A press by touch on the dimmed screen over the sheet: no device can reach the dev server. The tests send a touch's events in jsdom, which does not decide where a click lands. Read `notePress` in `frontend/src/components/ui/BottomSheet.tsx` and `swallowNextClick` in `frontend/src/components/ui/Scrim.tsx`.
- [ ] Every `Scrim` now takes presses whatever lies around it, the one beneath a picker's or a rating's list included, and not the dimmed screen's alone. Neither list was opened in the browser; their tests pass. Read `Scrim` in `frontend/src/components/ui/Scrim.tsx`.
