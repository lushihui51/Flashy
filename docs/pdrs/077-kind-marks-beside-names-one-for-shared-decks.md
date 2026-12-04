# PDR 077: Kind marks beside names, one for shared decks

## Status

Active

## Context

A user meets names of several kinds side by side. A practice's row names the practice above its decks, a deck's page names fields on every card, and a run's row names its day beside its practice. Elsewhere a name stands in a list of its own kind.

PDR 035 makes a practice and its runs two kinds of thing, and a deck's board is headed by the deck's name beside its practice's name.

Every icon the app draws is an outline of one stroke weight. PDR 087 gives ink to what is said and grey to what names or places something, and gives the app eight colors. PDR 090 draws what can be tapped as a white block with an outline and a shadow.

A character the app's font lacks is drawn by the device's fallback font, differently on each device, and "⚡" is a yellow emoji on most phones.

The count or heading beside a list already names the kind of its rows.

In NN/g's study of list indicators, a kind's word written before every name was the slowest pattern to read.

PDR 085 lists runs on Home, never practices. Each run's row there leads with the run's mark and day, and its practice's name sits close beside them.

A flash and a flash inside a circle are near alike at a phone's size.

PDR 069 lets a deck be shared, and lets every person it is shared with delete its cards and its fields, which takes other people's mastery of them. A practice can ask several decks, the user's own and shared ones alike. With one mark for every deck, nothing on a screen tells a shared deck from one that is the user's alone.

A shape with a filled part stands out in a list of outlines.

PDR 056 gave every deck, field, practice and run its mark wherever its name appears, each drawn as an outline, and one mark to every deck. This record replaces PDR 056 to give a shared deck a mark of its own, and restates the rest unchanged.

## Decision

We will give every deck, field, practice and run a mark of its kind wherever its name appears, but for a practice's name on a run's row, so the user reads a name's kind off the name itself.

A deck's mark is a stack of cards, a practice's a flash of lightning, and a run's the flash inside a circle, each drawn by the app as an outline in the color of the words beside it, never in a color of its own. A field's mark is its name in square brackets.

We will give a shared deck a mark of its own, in place of the deck's mark, wherever a deck's mark shows: the deck's stack of cards with its front card filled and a person on it.

We will put no mark beside the word that names its own kind, and none on a card.

On a run's row, the practice's name carries no mark. The row's mark is the run's, and the practice's name says which practice the run is of.

## Alternatives considered

### Marks typed as characters

Rejected because the stack and the flash have no character in the app's font that looks the same on every device.

### Marks filled in ink

Rejected because a filled stack merges into one shape, and a solid mark draws the eye before the name.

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

### A run's mark as the flash with speed lines, dashed, or with a dot

Rejected because each is near the plain flash at a phone's size, and a dashed mark reads as something that has not happened.

### The practice's mark beside its name on a run's row

Rejected because two near-alike marks side by side blur which of the two the row is.

### Words on a shared deck's row in Your library, with no mark

Rejected because nothing on a deck's page, in a practice or in a run would say the deck is shared.

### A list of their own for shared decks

Rejected because a deck the user shares with others would still look unshared.

### Two heads in place of the deck's shape

Rejected because it no longer reads as a deck.

### The deck's shape with a person drawn in outline

Rejected because it stands out least in a list.

### Words beside the shared deck's mark saying whose it is or how many people have it

Rejected because the mark tells enough.

## Consequences

**Positive**

- The user reads a name's kind off the name itself, without counting names or telling colors apart.
- The user sees each mark the same on every device.
- The user sees one mark on a run's row and reads the row as a run.
- The user tells a shared deck from one that is theirs alone on any screen that names it, before they change it.

**Negative**

- The user learns four marks and the brackets before reading them at a glance.
- The user gives every name a little more room on every row.

**Neutral**

- The user reads every field's name in square brackets, on a card as on the board.
- The user reads a practice's name on a run's row as the one name with no mark, and tells its kind by where it sits.
