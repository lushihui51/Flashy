# 069 — The app's dimming

Canvas: https://claude.ai/artifact/WCreDQsFk35UGy6JtFLvwR

## Goal

Outcome: Whatever dims the screen dims it at one strength, and the card's key and a guest's dimmed screen close from the keyboard as they do by a tap.

Scope: The cycle covers every layer that dims: the page beneath the menu, a sheet, a question the app asks, a picture or a recording opened from a card, a picker's list and the list to rate an answer; the card sheet beneath its open key; and the screen dimmed for a guest. It rebuilds the card sheet's key as an anchored panel, and has the screen dimmed for a guest answer Enter and Space. It leaves out the underlined places and the menu's "About & Privacy", which its drawings also show and later cycles build. The engineer does nothing before it is built.

Judgement: The engineer opens the menu, the sheet behind "+", a picker's list on New practice, the list to rate an answer, and "Cancel" on a New deck with a name typed, and sees one darkness behind each. On a completed run's page they open a card, open its key from the "i", and close it with Escape, with a press on the "i", with a press elsewhere in the sheet and with a press above the sheet; each closes the key alone. Logged out, they press "Start run" with Enter and bring the screen back with Enter, then with Space, then move to "Log in" and press Enter, which opens the log-in dialog. On a Mac or an iPhone they try Space in Safari, which no check here reaches.

## Records

- ADR 152: Radix Popover and one-strength scrim for anchored overlays
- ADR 153: One user guard for what guests cannot do

## Tasks

### T1 — The one dimming utility

**Status**

- [x]

**Goal**

Every layer that dims draws ink at 35% from one line of the stylesheet, and no component can write a strength of its own without a test failing.

**Dependencies**

None.

**Files**

- `frontend/src/index.css`
- `frontend/src/components/ui/Scrim.tsx`
- `frontend/src/components/ui/Scrim.test.tsx`
- `frontend/src/components/ui/PickerCombobox.tsx`
- `frontend/src/components/ui/BottomSheet.tsx`
- `frontend/src/components/ui/ConfirmDialog.tsx`
- `frontend/src/components/run/RatingChip.tsx`
- `frontend/src/components/run/FieldValue.tsx`
- `frontend/src/components/run/RunBreakdown.tsx`
- `frontend/src/components/shell/SideDrawer.tsx`
- `frontend/src/components/shell/GuestScrim.tsx`
- `frontend/src/components/shell/GuestScrim.test.tsx`
- `frontend/src/components/shell/AppShell.test.tsx`
- `frontend/src/test/dimming.test.ts` (new)

**Details**

- Everything that dims must do so at one strength, 35% of ink: the page beneath the menu, a sheet, a question the app asks, a picture opened from a card and an open list, a card beneath its open key, and the screen dimmed for a guest. (decided)
- The dimming must be written once, as one utility in `frontend/src/index.css`, and every layer that dims must write that utility, `Scrim` included. (decided)
- The utility is `@utility dimming`. Its one declaration is the background, ink at 35%: `background-color: color-mix(in oklab, var(--color-ink) 35%, transparent);`.
- The layers are the `Dialog.Overlay` of `SideDrawer`, `BottomSheet`, `ConfirmDialog` and `MediaChip` in `FieldValue.tsx`, the element `Scrim` renders, and the `key-layer` element in `CardSheetContent` in `RunBreakdown.tsx`. Each Radix overlay must stay Radix's own element.
- `Scrim` must take no strength from its caller (ADR 152). Its props become:

```ts
type ScrimProps = {
  lit: readonly RefObject<HTMLElement | null>[];
  onDismiss?: () => void;
};
```

- A source scan must fail on a component that writes ink at an opacity as a background. (decided)
- The scan is `frontend/src/test/dimming.test.ts`. It must catch each spelling Tailwind accepts for ink, `bg-(--color-ink)/50`, `bg-ink/50` and `bg-[var(--color-ink)]/50`, with any number or bracketed value after the slash and any variant before it, in every `.ts` and `.tsx` file under `frontend/src` but the tests. It must also fail when `dimming` in `index.css` is missing or draws anything but ink at 35%. Build it as `frontend/src/test/nameWrap.test.ts` is built: an exported function over the source's string and template literals, with cases of its own, then one case over the files.
- Drawing 57 shows the strength beneath the list to rate an answer and beside the menu.

**Out of scope**

- The card sheet's key as an anchored panel: T2. Here `key-layer` changes its class alone.
- Enter and Space on the screen dimmed for a guest, and the comment in `GuestScrim.tsx` that cites ADR 151: T3.
- The underlined places in the row above the progress bar in drawing 57: a later cycle.
- The menu's block "About & Privacy" in drawing 57, in place of "About" and "Privacy": a later cycle.
- The dimming behind Clerk's own dialogs, which Clerk draws: an unsettled decision.

**Done when**

- `npx vitest run src/test/dimming.test.ts` in `frontend/` passes, with a case that reports each of the three spellings, a case that passes `bg-(--color-ink)` with no opacity, a case that finds none in any source file, and a case that reads ink at 35% from `dimming` in `index.css`.
- `grep -rnE 'strength=|DIMMING' frontend/src` prints nothing.
- In headless Chromium, the computed background of the dimming layer is ink at an alpha of 0.35 for each of these: the open menu; the sheet "+" opens; "Discard this deck?", after "Cancel" on New deck with a name typed; the picker's list on New practice; the list to rate an answer on an active run's page; a picture opened from a card; the card sheet, and its `key-layer`, on a completed run's page; and, as a guest, the screen after a press on "Start run". The example holds no picture, so the check answers the run's read through Playwright's `page.route` with one field's `type` set to `image`.
- Screenshots of the run page with the list to rate an answer open, and of Your library with the menu open, at 390 by 844, show the darkness drawing 57 shows.

**Debrief**

- `npx vitest run src/test/dimming.test.ts` in `frontend/`: `Test Files 1 passed (1)`, `Tests 5 passed (5)`. The cases are `reports each spelling of ink at an opacity, variants and any value after the slash included`; `passes ink with no opacity, another colour, a comment and code`, whose first line holds `bg-(--color-ink)`; `finds none in any source file`; `reads the dimming utility, and nothing else, from a stylesheet`; and `reads ink at 35% from dimming in index.css, as its one declaration`. With `bg-(--color-ink)/50` put back on `BottomSheet`'s overlay and the utility at 50%, the third case reported `components/ui/BottomSheet.tsx: bg-(--color-ink)/50` and the last reported the 50%; both files were then restored.
- `grep -rnE 'strength=|DIMMING' frontend/src` printed nothing, with exit status 1.
- In headless Chromium, signed out of Clerk, at 390 by 844 and at 1440 by 900, every element with the class `dimming` computed `oklab(0.242969 -0.00863966 -0.0223459 / 0.35)`, ink at an alpha of 0.35. As a user: the menu's overlay, the sheet "+" opens, "Discard this deck?" (`confirm-scrim`) after "Cancel" on New deck with "Dimming check" typed, the picker's list on New practice, the list to rate an answer on Commands: Basic's active run, a picture opened from the "Command" field with the run's `/state` answered through `page.route` with that field's `type` set to `image`, and the card sheet on its completed run, then the sheet and `key-layer` with the key open. As a guest: each of those that a guest reaches, which is all but "Discard this deck?" and the picker's list, whose fields a guest has read-only; and the screen after a press on "Start run" on French from English. The check is `/tmp/claude-1000/s/065010784403/scratchpad/069-T1/check.js`.
- At 390 by 844, beside drawing 57 rendered at the same size, the run page with the list to rate an answer open and Your library with the menu open each dim the ground to `rgb(166, 171, 176)` at (370, 800), as both boards of drawing 57 do. Shots: `/tmp/claude-1000/s/065010784403/scratchpad/069-T1/cmp-rate-user.png`, `/tmp/claude-1000/s/065010784403/scratchpad/069-T1/library-menu-user-loaded.png`, `/tmp/claude-1000/s/065010784403/scratchpad/069-T1/cmp-menu-user.png`.
- Tests. Removed from `Scrim.test.tsx`: `dims at a fifth of ink for fifth and at a half for half`, since `Scrim` no longer takes a strength. Added there: `dims at the app's one strength`, which asserts the class `dimming`, since ADR 152 requires `Scrim` to dim at the one strength everything dims at, the class is the only sight of it jsdom gives, and nothing else fails if `Scrim` loses it. Now asserting something else: in `GuestScrim.test.tsx`, `renders nothing while closed, and the scrim alone while open, with no sentence and no move of focus`, named before with "at half of ink", no longer asserts a class, since `GuestScrim` passes no strength and its strength is `Scrim`'s alone; in `AppShell.test.tsx`, `dims the screen from the context and brings it back on a press on Log in, on a press on the guest's banner and on a change of address` asserts that the scrim is shown rather than its class, since the screen dimmed is the promise and its class is not. Added in `dimming.test.ts` but not named by the Done when: `reads the dimming utility, and nothing else, from a stylesheet`, the exported function's case of its own the Details ask for, which holds that the scan fails when `dimming` is missing.
- The doc comment on `GuestScrim` named the dimming "half of ink", which this change made false; it now says "the whole screen dimmed". The comment that cites ADR 151 and the one on `onClose` are left to T3.
- The scan leaves out `src/test/` as well as every `.test.` file, as `pxLiterals.test.ts` and `theme.test.ts` do, since the helpers there are the tests' own.

Close calls:

- [x] The scan reads a class whole in one string or template piece, so ink at an opacity assembled from two pieces, as `'bg-ink/' + n`, or drawn by an inline style, passes it; `theme.test.ts` still refuses `rgba(` and a hex. Read `inkBackgrounds` in `frontend/src/test/dimming.test.ts`. Settled: the task asks for the three spellings Tailwind accepts; Tailwind builds no class from a name assembled in two pieces, so such a layer would draw nothing.
- [x] Chromium reports the utility's colour in oklab, not in rgb, so the evidence reads the alpha after the slash; a browser with no `color-mix` gets Tailwind's built fallback `#17212b59`, an alpha of 89/255, about 0.349. Read `.dimming` in the built stylesheet. Settled: the alpha after the slash is the one drawn, and 0.349 cannot be told from 0.35.
- [x] A person sees the menu, a sheet, a question the app asks, a picture and a guest's dimmed screen lighter than before (a half of ink to 35%), and a picker's list and the list to rate an answer darker (a fifth to 35%); only a person on a device judges how each reads. Settled: the engineer looked and the dimming looks right.

### T2 — The card sheet's key

**Status**

- [x]

**Goal**

The key of a card opened from a completed run closes alone, by Escape, by the "i" and by a press anywhere outside it, and leaves the sheet open with focus on the "i".

**Dependencies**

- T1: the `dimming` utility; `Scrim` with no strength.

**Files**

- `frontend/src/components/ui/Scrim.tsx`
- `frontend/src/components/ui/Scrim.test.tsx`
- `frontend/src/components/ui/BottomSheet.tsx`
- `frontend/src/components/ui/KeyButton.tsx`
- `frontend/src/components/ui/KeyButton.test.tsx`
- `frontend/src/components/run/RunBreakdown.tsx`
- `frontend/src/components/run/RunBreakdown.test.tsx`

**Details**

- The card sheet's key must open from the "i" as a Radix Popover, non-modal, with `Scrim` as a React child of its content (ADR 152). (decided)
- `Scrim` must take the name of one element to dim in place of the whole window, here the sheet's panel, and must still cover the window and catch every press outside the key. (decided)
- `Scrim`'s props become the following. With `dims` given, it dims that element's box alone, in that element's own corners and less the holes, and follows the box on every animation frame as it follows each hole. With `dims` left out, it dims the whole window. With `dims` naming an element that is not mounted, it dims nothing and still catches every press.

```ts
type ScrimProps = {
  lit: readonly RefObject<HTMLElement | null>[];
  /** The one element to dim in place of the whole window. */
  dims?: RefObject<HTMLElement | null>;
  onDismiss?: () => void;
};
```

- `BottomSheet` gains `panelRef?: RefObject<HTMLDivElement | null>`, set on its `Dialog.Content`, through which `RunBreakdown` names the panel.
- `KeyButton` must be the Popover's trigger, since Radix returns focus to the trigger and closes on a press on it without opening again. Its props become `{ open: boolean } & ComponentPropsWithRef<'button'>`, passed on to its `<button>`, and it keeps its type, its spoken "Key" and its `aria-expanded`.
- The element left lit is the `<span>` around `KeyButton`, whose white ring drawing 56 shows lit with the "i".
- The key keeps its role `dialog` and its spoken name "Key", and `CardSheetContent` keeps the state `keyOpen`, which `docs/vocabulary.md` names.
- `Popover.Content` must go into a `Popover.Portal`, as in `RatingChip`: the sheet's panel starts a stacking context at `z-30`, and a key drawn inside it would lie beneath `Scrim`.
- `Popover.Content` sits in a wrapper Radix positions with a transform, and a fixed element inside a transformed one is placed by that element and not by the window. So `Scrim` goes into a portal of its own inside `Popover.Content`: React's tree, which Radix judges by, still holds it there.
- Drawing 56 places the key with its left edge 23px right of the "i" button's left edge and its top 3px above that button's bottom. `side="bottom"`, `align="start"`, `sideOffset={-3}`, `alignOffset={23}` and `collisionPadding={16}` give that at the default text size. The key stacks at `z-60`, above `Scrim`.
- At a large text size the key must stay inside the window: cap its width and its height at what Radix measures as available, as `PickerCombobox` does for its panel, and let it scroll past that.
- The key holds nothing to focus, so opening it moves focus to the key itself, which takes `focus:outline-none` as the app's other panels do.
- The hand-drawn `key-layer`, and the comment on stacking above it, go.

**Out of scope**

- The underlined places in the row at the top of drawing 56: a later cycle.
- The marks, the words and the layout inside the key: never; they stay as `MarksKey` draws them.
- Any other sheet's panel named to `Scrim`: never in this cycle.

**Done when**

- `npx vitest run src/components/run/RunBreakdown.test.tsx src/components/ui/Scrim.test.tsx src/components/ui/KeyButton.test.tsx` in `frontend/` passes, with these cases among them: `the "i" opens the key, which names the seven marks, and a press on the dimming closes it`; `Escape closes the key alone and returns focus to the "i"`; `a second tap on the "i" closes the key`; and, in `Scrim.test.tsx`, `dims the one element it is given, in its corners, and still catches a press beside it`.
- `grep -rn 'key-layer' frontend/src` prints nothing.
- In headless Chromium, on a completed run's page at 390 by 844 and at 1440 by 900, with a card's sheet and its key open, each of these closes the key, leaves the sheet open and leaves focus on the "i": Escape; a press on the "i"; a press inside the sheet; a press on the page above the sheet; a press on the app's header.
- In the same check, the dimming has two layers, one over the window and one whose box equals the sheet's panel, each at an alpha of 0.35, and a screenshot at 390 by 844 shows the key, the lit "i" and the dimmed sheet as drawing 56 does.
- In the same check with Chromium's default text size at 32px, the key's box lies inside the window.

**Debrief**

- `npx vitest run src/components/run/RunBreakdown.test.tsx src/components/ui/Scrim.test.tsx src/components/ui/KeyButton.test.tsx` in `frontend/`: `Test Files 3 passed (3)`, `Tests 66 passed (66)`, the four named cases among them.
- `grep -rn 'key-layer' frontend/src` printed nothing, with exit status 1.
- In headless Chromium, signed out of Clerk, as a guest on French from English's completed run and as a user on Commands: Basic's, at 390 by 844 and at 1440 by 900, each of Escape, a press on the "i", a press inside the sheet, a press 40px above the sheet and a press on the app's header left the key closed, the sheet open, focus on the "i" (`button Key`) and the address unchanged: 20 passes of 20. Opening the key put focus on the key itself. The key's left edge lay 23px right of the "i"'s, and its top 2.8px (guest) or 3.2px (user) above the "i"'s bottom. The check is `/tmp/claude-1000/s/065010784403/scratchpad/069-T2-fresh/check.js`, its output `result-guest.txt` and `result-user.txt` beside it.
- In the same check, the elements with the class `dimming` were two at every size and viewer: one at the window's box, `0,0 390x844` or `0,0 1440x900`, and one at the panel's box, as `0,384.2 390x459.8` against the panel's `0,384.2 390x459.8`, rounded `20px 20px 0px 0px` as the panel is; each at an alpha of 0.35. `/tmp/claude-1000/s/065010784403/scratchpad/069-T2-fresh/key-open-user.png` beside `/tmp/claude-1000/s/065010784403/scratchpad/069-T2-fresh/drawing-56C.png` shows the key, the "i" lit in its white ring and the sheet dimmed as drawing 56 does.
- With Chromium's default text size at 32px, the key's box lay inside the window each time: at 390 by 844, `16,146 358x415` (guest) and `16,437 358x390.6` (user, capped at the height Radix measured and scrolling); at 1440 by 900, `114,415 480x313` and `114,338 480x313`.
- Tests. Now asserting something else in `RunBreakdown.test.tsx`: `the "i" opens the key, which names the seven marks, and a press on the dimming closes it`, named before with "a tap on the layer", presses `Scrim` in place of `key-layer`, which goes, and now asserts focus on the "i" as well, which the Goal promises; `a second tap on the "i" closes the key` now asserts the sheet stays open too, which the Goal promises and which a press on the "i" could break, since Radix judges it outside the key. Added in `Scrim.test.tsx` but not named by the Done when: `follows the element it dims when its box moves between two frames` and `dims nothing when the element it is given is not mounted, and still catches a press`, since both are what `dims` promises in Details and nothing else fails if either breaks.
- `Scrim` with `dims` keeps its window-wide element, which catches every press and carries the clip path of the holes, and draws the dimmed box as an element inside it, so the holes are cut from the box by that one clip path.
- The `<span>` around `KeyButton` lost its `z-3`, which stacked it above `key-layer` and the key drawn in the sheet; it is lit through its hole now.
- `Popover.Content` prevents an outside interaction on the "i" itself: Radix counts that press as outside the key and then returns no focus, which left focus to wherever the browser put it on the press.

Close calls:

- [x] Tab and Shift+Tab keep focus on the open key, as Radix's popover loops focus inside its content and the key holds nothing to focus; a keyboard user leaves it by Escape alone, which returns focus to the "i". Read `Popover.Content` in `CardSheetContent` in `frontend/src/components/run/RunBreakdown.tsx`. Settled: the engineer accepts it as it is, since the key holds nothing to move to and Escape closes it.
- [x] With the text at 32px on a phone, Radix moves the key off the place drawing 56 gives it wherever it would leave the window, as for a guest, whose key stood at the top 146px over the card's title; only a person judges how that reads. Settled: the engineer accepts it as it is, since part of the key would otherwise lie outside the window.
- [x] The key's top lies 2.8px or 3.2px above the "i"'s bottom rather than 3px, since the "i" sits at a fractional height and Radix places the key at whole pixels; only a person can say whether 0.2px reads against drawing 56. Settled: it is the rounding of the offsets the task gives, and 0.2px is under one pixel of any screen.
- [x] The screenshot's header shows "Log in" where drawing 56 shows the account's circle, since every check runs signed out of Clerk; the header stays undimmed beneath the key, as drawing 56 draws it. Settled: the drawing shows a logged-in user's header, which this task does not touch.

### T3 — A guest's dimmed screen by keyboard

**Status**

- [x]

**Goal**

A guest at a keyboard brings the dimmed screen back with Enter or Space, which do nothing more unless pressed on "Log in".

**Dependencies**

- T1: `GuestScrim` with no strength to pass.
- T2: no interface; this task's last criterion checks the key T2 builds.

**Files**

- `frontend/src/components/shell/GuestScrim.tsx`
- `frontend/src/components/shell/GuestScrim.test.tsx`
- `frontend/src/components/shell/AppShell.test.tsx`

**Details**

- While the screen is dimmed for a guest, Enter or Space must do what a tap does: on "Log in" it opens the log-in dialog, and on anything else it brings the screen back and does nothing more. (decided)
- The existing key listener of `GuestScrim` must answer Enter and Space as well as Escape, when the key goes down. Unless focus is inside "Log in", it must first prevent the key's own action. The screen must keep its two listeners. (decided)
- The key listener must follow ADR 153, and the comment above the line that adds it must no longer cite ADR 151. Whether the changed code carries a comment, and whether that comment cites a record, is the builder's verdict by the comment rules.
- Escape keeps its own action, since an open sheet hears Escape first and leaves it to this screen.
- A key held down sends `keydown` again with `repeat` true. The listener must prevent such a repeat of Enter or Space and leave the screen dimmed, so that a guest who holds Enter on the control that dimmed the screen does not see it come back and dim by turns. (decided)
- The doc comment on `onClose` in `GuestScrimProps` names Escape alone, and follows.

**Out of scope**

- A third listener, for the key coming up: never, unless Safari is seen to press a control on Space although the key was prevented.
- Focus moved to "Log in", or the page beneath made unreachable by keys: never (ADR 153).
- Enter or Space closing a picker's list, the list to rate an answer or the card sheet's key by a rule of this cycle: never; each keeps what Radix and its own handlers do.

**Done when**

- `npx vitest run src/components/shell` in `frontend/` passes, with these cases among them in `GuestScrim.test.tsx`: `closes on Enter and on Space and prevents each, with focus outside "Log in"`; `closes on Enter and on Space and prevents neither, with focus on "Log in"`; `stays open on a repeated Enter and prevents it`; and `adds its two listeners when it opens, keeps them through a re-render that hands it a new onClose, and removes them when it closes`.
- `uv run pytest tests/api_tests/test_record_citation_guard.py -q` prints `2 passed`.
- In headless Chromium, as a guest on a practice's page with "Start run" focused, Enter dims the screen, and then Enter, Space and Escape each bring it back with the address and the focus unchanged.
- In the same check, with the screen dimmed and "Log in" focused, Enter and Space each bring the screen back and open Clerk's dialog.
- In headless Chromium, the cycle's Judgement holds but for Safari: one alpha of 0.35 behind the menu, the sheet, the picker's list, the list to rate an answer, "Discard this deck?" and the screen dimmed for a guest, and the card's key closed alone by Escape, by the "i", by a press in the sheet and by a press above it.

**Debrief**

- `npx vitest run src/components/shell` in `frontend/`: `Test Files 10 passed (10)`, `Tests 90 passed (90)`, the four named cases among them. With `GuestScrim.tsx` as it stood before this task, the three new cases in `GuestScrim.test.tsx` failed.
- `uv run pytest tests/api_tests/test_record_citation_guard.py -q` printed `2 passed in 0.04s`; before this task it failed on `frontend/src/components/shell/GuestScrim.tsx:35: ADR 151 — Superseded by ADR 153`.
- In headless Chromium, signed out of Clerk, as a guest on French from English's practice page, at 390 by 844 and at 1440 by 900: with "Start run" focused, Enter dimmed the screen, and then Enter, Space and Escape each brought it back with the address `/practices/62a330b3-4e5e-464c-bb82-0715829e1e20` unchanged and focus on "Start run", 6 passes of 6. With the listener closing the screen on Enter and Space but preventing neither, the same check left the screen dimmed after each, "Start run" having been pressed again. In the same check, Enter held on "Start run", one keydown then two with `repeat` true, left the screen dimmed after each and after the key came up, with the address unchanged. The check is `/tmp/claude-1000/s/065010784403/scratchpad/069-T3/check.js`, its output `result-keys.txt` beside it.
- In the same check, with the screen dimmed and "Log in" focused, Enter and Space each brought the screen back and opened Clerk's dialog, 4 passes of 4; `/tmp/claude-1000/s/065010784403/scratchpad/069-T3/login-enter-390x844.png` shows the dialog.
- The Judgement but for Safari, in headless Chromium signed out of Clerk at both sizes: every element with the class `dimming` computed `oklab(0.242969 -0.00863966 -0.0223459 / 0.35)` behind the menu, the sheet "+" opens, the picker's list on New practice, the list to rate an answer, "Discard this deck?" after "Cancel" on New deck with "Dimming check" typed, a picture opened from a card, the card sheet and its key, and the screen a guest dims by "Start run"; the picker's list and "Discard this deck?" as a user, the guest's screen as a guest, the rest as both. The card's key, opened from the "i" on a completed run, closed alone, leaving the sheet open and focus on the "i", on Escape, on a press on the "i", on a press in the sheet, on a press above it and on a press on the app's header: 20 passes of 20 over both viewers and sizes. The checks are T1's and T2's, run again as `/tmp/claude-1000/s/065010784403/scratchpad/069-T3/dimming.js` and `/tmp/claude-1000/s/065010784403/scratchpad/069-T3/key.js`, their output `dimming-guest.txt`, `dimming-user.txt`, `result-guest.txt` and `result-user.txt` beside them. The view was switched to a user's for them and back to a guest's after.
- Tests. Added in `AppShell.test.tsx` but not named by the Done when: `brings the dimmed screen back on Enter and on Space, which press nothing beneath it but Log in`, since the cases in `GuestScrim.test.tsx` assert that a key is prevented and not that the control beneath goes unpressed, which is what the Goal promises; it fails when the listener closes the screen without preventing the key. `stays open on a repeated Enter and prevents it` holds a repeated Space, and a repeat on "Log in", as well. Now asserting something else in `GuestScrim.test.tsx`: `calls onClose on a pointerdown on the scrim, on a pointerdown on a lit element and on Escape, on no key but Escape, Enter and Space, and on none of them once closed`, named before with "on no other key", no longer holds Enter and Space among the keys that leave the screen dimmed, since ADR 153 has them close it.
- The comment above the lines that add the listeners cites no record now; the comment on the Enter and Space branch of `onKeyDown` cites ADR 153, which a reader changing which key is prevented must read for its Safari consequence.
- The listeners' effect depends on `logIn` as well as `open`, since `onKeyDown` reads it; `AppShell` passes one ref for its lifetime, so the listeners are still added once each time the screen dims. "Focus inside Log in" is read from the keydown's target, the focused element.

Close calls:

- [x] Space in Safari, on a Mac or an iPhone, is unchecked: ADR 153 has Safari possibly pressing the focused control although the key was prevented, which would dim the screen again at once; no check here reaches Safari, and the Judgement leaves it to a person on a device. Read `onKeyDown` in `GuestScrim` in `frontend/src/components/shell/GuestScrim.tsx`. Settled: the engineer pressed Space in Safari, and it works as expected.
