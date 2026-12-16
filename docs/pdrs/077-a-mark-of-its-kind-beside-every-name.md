# PDR 077: A mark of its kind beside every name

## Status

Active

## Context

A user meets names of several kinds side by side. A practice's row names the practice above its decks, a deck's page names fields on every card, and a run's row names its day beside its practice. Elsewhere a name stands in a list of its own kind.

PDR 035 makes a practice and its runs two kinds of thing, and a deck's board is headed by the deck's name beside its practice's name.

The vocabulary gives each kind its mark: a stack of cards for a deck, a flash of lightning for a practice, the flash inside a circle for a run, and a field's name in square brackets. Every icon the app draws is an outline of one stroke weight, and a mark filled in solid ink draws the eye before the name beside it. PDR 087 gives ink to what is said and grey to what names or places something, and gives the app a small set of colors. PDR 090 draws what can be tapped, by default, as a white block with an outline and a shadow.

A character the app's font lacks is drawn by the device's fallback font, differently on each device, and "⚡" is a yellow emoji on most phones.

The count or heading beside a list already names the kind of its rows.

In NN/g's study of list indicators, a kind's word written before every name was the slowest pattern to read.

PDR 085 lists runs on Home, never practices. Each run's row there leads with the run's mark and day, and its practice's name sits close beside them.

A flash and a flash inside a circle are near alike at a phone's size, so on a run's row the practice's name carries no mark.

PDR 069 lets a deck be shared, and lets every person it is shared with delete its cards and its fields, which takes other people's mastery of them. A practice can ask several decks, the user's own and shared ones alike. With one mark for every deck, nothing on a screen tells a shared deck from one that is the user's alone.

PDR 056 gave every deck, field, practice and run its mark wherever its name appears, named each mark's shape and had each drawn as an outline, gave one mark to every deck, and named the one row where a mark is left off. This record replaces PDR 056 to say what the marks are for, so that a kind can have a second mark, and leaves each mark's shape to the vocabulary.

## Decision

We will give every deck, field, practice and run a mark of its kind wherever its name appears, so the user reads a name's kind off the name itself. A card has no mark.

Each mark looks the same on every device, and takes the color of the words beside it, never a color of its own.

A kind may have a second mark where the user needs to tell some of its things from the rest.

We will leave a mark off where it would not help the user read the kind: beside the word that names its own kind, and beside a mark so like it that the two would blur.

## Alternatives considered

### Marks typed as characters

Rejected because the stack and the flash have no character in the app's font that looks the same on every device.

### Brackets only where a field stands beside names of other kinds

Rejected because the mark would mean one thing on the board and nothing on a card.

### Kinds told apart by their place in a line

Rejected because the user must count the names, and with one or two names there is nothing to count.

### A color for each kind

Rejected because it fails anyone who cannot tell the colors apart, and gives PDR 087's colors meanings it does not give them.

### A kind's word before every name

Rejected because it adds words to every line, and was the slowest pattern in NN/g's study.

### The mark beside its kind's word as well

Rejected because two signs before one word say the same thing twice, and the count or heading beside a list already names its kind.

### Every name marked, even beside a mark near alike

Rejected because two near-alike marks side by side blur which of the two the row is.

### One mark for each kind, whatever the user needs to tell apart

Rejected because nothing on a screen would then tell some things of a kind from the rest, where the user needs to before they act.

## Consequences

**Positive**

- The user reads a name's kind off the name itself, without counting names or telling colors apart.
- The user sees each mark the same on every device.
- The user is never left to tell two near-alike marks apart on one row.
- The user tells some things of a kind from the rest by a second mark, wherever it matters to them.

**Negative**

- The user learns a mark for each kind before reading them at a glance.
- The user gives every name a little more room on every row.

**Neutral**

- The user meets a field's name with its mark on a card as on the board.
- The user reads a name left without its mark by where it sits.
