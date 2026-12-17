# ADR 153: One user guard for what guests cannot do

## Status

Active

## Context

PDR 098 lets a visitor who is not logged in, a guest, see how everything in Flashy is done and do none of what only a user can. By default, whatever a user fills in or acts on opens for a guest greyed and unchangeable. Every press of a guest on what only a user can do, a press on anything greyed included, dims the whole screen but for the words that tell them to log in and the way to do it. A tap anywhere else brings the screen back as it was.

PDR 098 reaches what is not a form and what would change nothing in the example library. PDR 097 has Flashy show how an AI assistant is connected. A sheet is to show that, greyed for a guest, and to hold a button that copies Flashy's address and writes nothing.

A guest is to choose a rating for each answer on a run's card and see it there, and the press that moves on to the next card is to dim the screen. A chosen rating is written only to the run page's address.

While the screen is dimmed, Enter or Space is to do what a tap does: on "Log in" it opens the log-in dialog, and on anything else it brings the screen back and does nothing more. The guest's focus is on the control they pressed, so either key would press that control again.

In Chromium and Firefox, Enter presses a focused button when the key goes down and Space when it comes up, and preventing the key's own action when it goes down stops the press for both. Safari is not checked.

`useViewer()` says whether a guest or a user is looking (ADR 132). A page owns its mutations (ADR 088).

A browser gives a handler no press on a `disabled` control. A Create or Save that is not ready stays pressable through `aria-disabled` (ADR 097). Every bar at the foot is `FormBar`, a form's Done alone included (ADR 127).

A guest's request to a writing route gets 401, and no request of a guest's can change the example library (ADR 145).

The app's `Scrim` dims the window at the one strength everything in the app dims at, cuts a hole over each element its caller names and follows it, lets a press on the dimming reach nothing beneath and locks the page's scroll. A press inside a hole reaches the element beneath it and never the scrim (ADR 152).

A sheet is `BottomSheet` in `frontend/src/components/ui/BottomSheet.tsx`, a modal Radix Dialog (ADR 016). While a modal dialog is open, Radix lets nothing outside its content take a press, and closes the dialog on a press outside it and on Escape.

Radix closes a Popover on Escape and on a press outside it only while a `Popover.Content` is mounted. A Popover moves focus into its content when it opens and closes when focus moves outside it, unless the app prevents each. Radix does not document its `DismissableLayer` as a part to build on.

The guest's banner and "Log in" sit in `AppShell`'s header, which stacks beneath `Scrim`. `AppShell` already holds the menu, two sheets, the change of viewer and the header's height.

jsdom does no layout (ADR 017).

ADR 151 made the same decision, with the screen closed by a press and by Escape alone, and dimmed at the stronger of two strengths. Enter and Space are now to answer as a tap does, and `Scrim` has one strength, so this record restates ADR 151.

## Decision

We will have a control ask one hook, `useUserGuard()`, before it does anything only a user can do, whether or not it writes. The hook returns a function that, for a user, runs the control's handler and, for a guest, dims the screen and runs nothing. Opening what only shows is not guarded, and neither is a choice written only to the address.

A surface drawn for a guest, a form or not, reads `useViewer()`, greys what it holds, marks each control `readOnly` or `aria-disabled` and never `disabled`, and passes each press through the guard. A form drawn for a guest renders Done alone in `FormBar`.

We will draw the screen dimmed for a guest as one component, `GuestScrim`, mounted once by `AppShell`. `AppShell` holds whether it is open, and through one context gives the guard the way to open it and tells every sheet that it is open. It is no Radix Popover or Dialog: while open it renders `Scrim` alone, with the guest's banner and "Log in" lit and nothing else.

It closes on a press anywhere and on Escape, Enter or Space, through listeners of its own on the document that live only while it is open, and `AppShell` closes it on a change of address. A key that closes it acts on nothing beneath it, and on "Log in" does what a press there does.

While the dimmed screen is open, every `BottomSheet` ignores a press outside it and Escape, and `GuestScrim` makes the elements it leaves lit take presses. A press on "Log in" closes the sheet with the dimmed screen.

## Alternatives considered

### The guard asked only where a control writes

Rejected because a guest could act on what writes nothing and is still a user's alone.

### The name `useWriteGuard`

Rejected because the next developer would guard only what writes.

### The API client refusing a guest's write and dimming the screen

Rejected because a form must grey before any request, and the page would be left as after a failed request, not as it was.

### The choosing of a rating kept behind the guard

Rejected because the guest is to see the chosen rating on the answer.

### A guest's ratings held in component state

Rejected because they would be lost on a reload, and would need a second path beside the user's.

### One listener in the shell catching presses on controls that carry a mark

Rejected because the mark is as easy to forget as the guard, and says nothing in the handler.

### A guest's controls `disabled`

Rejected because the press would reach nothing, and the screen would never dim.

### A Radix Dialog for the dimmed screen

Rejected because "Log in" would be dead beneath it.

### A Radix Popover with an empty `Popover.Content`

Rejected because the developer would find a popover with no panel, anchored and positioned for nothing, and would keep both focus preventions.

### Radix's `DismissableLayer` listed as a package

Rejected because Radix does not document it as a part to build on, and an upgrade could change it with no notice.

### `AppShell` rendering `Scrim` itself, with no component

Rejected because `AppShell` would hold the listeners in an effect told when the screen is dimmed, beside the menu, two sheets, the change of viewer and the header's height.

### Escape as the only key that closes the screen

Rejected because Enter or Space would act on the page beneath the dimming, which would stay.

### Focus moved to "Log in" while the screen is dimmed

Rejected because Enter would then always open the log-in dialog, and never bring the screen back.

### The page beneath made unreachable by keys

Rejected because focus would leave the control the guest pressed.

### The sheet closed before the screen dims

Rejected because the screen would not come back as it was.

### A guest's sheet drawn without a Radix Dialog

Rejected because it would be a second way to build a sheet.

## Consequences

**Positive**

- The developer guards a handler by asking whether a guest may do what it does, and has a new control dim the screen with nothing to build.
- The guest meets one dimmed screen at every such press, and brings the page or the sheet back as it was by pressing anywhere, or by Escape, Enter or Space.
- The guest's focus stays on the control they pressed, and the developer writes no focus prevention, anchor or positioning for it.
- The guest's chosen ratings stay in the address through the dimmed screen and a reload.

**Negative**

- The guest who presses a writing control that forgot the guard reads that control's failure sentence, after a 401, and the example library is unchanged.
- The guest who presses a control that writes nothing and forgot the guard does what only a user is to do, with nothing failing.
- The developer keeps a guest's rendering of each form, and of each other surface a guest meets greyed, as it changes.
- The developer keeps the closing on a press and on a key correct by hand, since the listeners are the app's own.
- The guest on Safari sees the screen dim again at once on Space, if Safari presses the control despite the prevented key.
- The developer checks in a browser, as a guest, that one press closes the dimmed screen alone over a sheet and that "Log in" there opens the log-in dialog.
- The developer who opens the dimmed screen over a Radix dialog that is no `BottomSheet`, or over a list, has one Escape close both.

**Neutral**

- The developer finds the guard, the context and `useViewer()` in one module, `frontend/src/lib/viewer.ts`.
- The guest who presses "Log in" on the dimmed screen closes it and opens Clerk's dialog with the one press.
