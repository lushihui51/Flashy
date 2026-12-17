# ADR 152: Radix Popover and one-strength scrim for anchored overlays

## Status

Active

## Context

Every modal overlay is a Radix Dialog, with its scrim, focus trap, scroll lock and Escape taken from the library rather than written by hand, since each is easy to get subtly wrong (ADR 016).

An anchored overlay is a small panel beside the control that opened it, dismissed by a press outside it. It needs positioning against the control and the window, outside-dismiss, and focus return.

A picker's list and a rating's list are each a Radix Popover over the app's `Scrim`, with a hole over the control that opened the list. The user types in a picker's input while its list is open.

While such a list is open, the page is to be dimmed but readable, with the control and its list bright, and a tap on the dimmed page is to close the list and act on nothing.

The card sheet is a `BottomSheet`, a Radix Dialog whose own overlay dims the page and closes the sheet when pressed. The sheet's key is to open over the sheet from an "i" and dim only the sheet. A tap on the "i" or anywhere outside the key, and Escape, are to close the key and leave the sheet open. Today the key is drawn by hand inside the sheet's content.

PDR 098 dims the whole screen at a guest's press on what only a user can do, but for the banner that tells them to log in and "Log in" itself. A tap anywhere else brings the screen back as it was. No panel opens there, and neither element left lit is the control that was pressed.

The guest's banner spans the column above the top bar. "Log in" stands at the right of the top bar, on one row with the menu button, the logo and "+". Both sit in `AppShell`'s header, whose height changes while the app runs as the connection banner comes and goes (ADR 127), so they can move while a screen is dimmed.

Everything that dims in Flashy is to do so at one strength: what lies behind the menu, a sheet, a question the app asks, an opened picture, an open list and the card sheet's key, and the screen dimmed for a guest. Today `Scrim` dims at a fifth or at a half of ink, as its caller names.

Every scrim is fixed to cover the window (ADR 136).

A page beneath a dimmed screen scrolls under a finger or a wheel unless its scroll is locked.

A box measured when a scrim mounts and when the window is resized goes stale when its element moves for any other reason. `Scrim` is mounted only while something is dimmed.

A press inside a hole reaches the element beneath it and never the scrim.

Radix Popover's modal mode traps focus in the panel and hides everything outside it, the input included.

Radix decides what counts as inside a layer by React's component tree.

A layer lifted by `z-index` stays beneath any ancestor that starts its own stacking context, such as a dialog. `AppShell`'s header starts one, beneath `Scrim`.

The app has a positioning library only through Radix, and does not list it as a package of its own.

jsdom does no layout (ADR 017) and has no `ResizeObserver`, which the popover's arrow measures its anchor through.

A translucent colour is one of the app's eight colours at an opacity (ADR 090).

ADR 133 made the same choice of Popover and `Scrim`, with the caller naming one of two strengths and a bounded `Scrim` covering its bound alone. Everything is now to dim at one strength, and a tap beside the sheet is to close the key and not the sheet, so this record restates ADR 133.

## Decision

We will build an anchored overlay with `@radix-ui/react-popover`, never by hand, and keep it non-modal, so that focus can stay on the control that opened it.

We will have the app's own `Scrim` dim what lies behind an anchored panel, from the popover's portal beneath the panel, and dim a screen on which no panel opens. `Scrim` dims in ink at the one strength everything in the app dims at, and takes no strength from its caller.

`Scrim` dims the whole window, or one element its caller names. It cuts a hole over each element its caller names to stay lit, in that element's own corners, and measures each such element's box on every animation frame, so that the hole follows its element whatever moves it.

Whatever it dims, `Scrim` covers the window and catches every press outside the panel and the holes. The press closes the panel, where there is one, and reaches nothing beneath. The page's scroll is locked while `Scrim` is open.

We will render the `Scrim` of a panel inside a dialog as a React child of `Popover.Content`, so that Radix counts a press on it as inside both layers, and the press closes the panel and not the dialog.

## Alternatives considered

### A popover built by hand

Rejected because positioning, outside-dismiss and focus return are each easy to get subtly wrong, and each would be kept correct by hand.

### Radix Popover in modal mode

Rejected because it takes focus off the input, so typing would move into the panel.

### A Radix Dialog holding the list

Rejected because it takes focus the same way, and has no anchoring.

### The list in place, with a dim layer and the control lifted by `z-index`

Rejected because the control would stay dimmed, with nothing to show it, under any ancestor that starts its own stacking context, and the list would be positioned by hand against the window's edges.

### Radix's outside-dismiss with no layer to catch the press

Rejected because the press that closes the list would also act on what lies beneath it.

### A modal Popover with a scrim that only dims, for a panel with no input

Rejected because it would leave two ways to build one dimmed panel.

### A panel and dim layer drawn inside the dialog's content

Rejected because it would cover the scrolled content rather than the visible dialog, and outside-dismiss, Escape and focus return would be written by hand.

### A second scrim component for a screen with no panel

Rejected because the hole, the caught press and the scroll lock would be written twice.

### A strength named by the caller

Rejected because any caller could then dim at a strength of its own.

### A bounded `Scrim` that catches presses over its bound alone

Rejected because a press beside the sheet would reach the sheet's own overlay, and close the sheet.

### One hole over a box enclosing the guest's banner and "Log in"

Rejected because the box would also hold the menu button, the logo and "+", which PDR 098 dims.

### The elements left lit lifted above the scrim by `z-index`

Rejected because they sit inside the header's stacking context, and could not rise above a scrim outside it.

### The scrim beneath the header, with a second dim layer inside the header

Rejected because two layers would be opened and closed together, and the header would know about the dimmed screen.

### The holes measured again when the header's height changes

Rejected because `Scrim` would then know about the shell, and an element that moves for any other reason would be missed.

### The positioning library's own watcher

Rejected because the app would be importing a package it does not list.

## Consequences

**Positive**

- The developer has one way to build an anchored panel, whether it stands on a page or inside a dialog.
- The user keeps typing in a list's input while the page is dimmed, the control stays bright, and a tap on the dimmed page closes the list and acts on nothing.
- The user closes the card sheet's key by a tap anywhere outside it or by Escape, and keeps the sheet.
- The user sees each hole stay over its element whatever moves it.
- The user meets the same dimming behind a list, behind the card sheet's key and on the screen dimmed for a guest.

**Negative**

- The project carries a second Radix dependency.
- The developer keeps a `ResizeObserver` stub in `src/test/setup.ts` for every test file that renders a popover.
- The developer keeps the scrim's holes, its catch and its scroll lock correct by hand, since they are the app's own.
- The developer checks a hole's place in a browser, since jsdom does no layout.
- The developer relies on Radix judging inside by React's tree, and a change to that would let a tap on a dialog's `Scrim` close the dialog too, with no error.
- The developer who names an element that is not mounted gets no hole and no error, and the element dims.
- The user's browser reads one box a frame for each lit element while a scrim is open.

**Neutral**

- The developer leaves to the product side whether a control opens a popover or a dialog.
