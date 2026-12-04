# PDR 066: A text first field naming a deck's cards

## Status

Active

## Context

A card holds one value per field of its deck and no name of its own.

Where a card is shown compactly, as a row in a list or in a run's summary, one value stands for it.

The fields a card shows as prompts can differ from one attempt to the next under random draw.

A rule the deck's form shows is one the user can act on; a rule it does not show is met in the lists.

PDR 034 gives a deck's form the deck's fields, so the deck's form is the one place the user sets a deck's field order. A new deck starts with a term field first and a definition field second.

PDR 065 gives every field one type, text, image or audio. An image or a sound cannot be read as a name in a list, and cards named by one would read alike there.

PDR 006 named a card by the value of its deck's first field, whatever that field held. This record replaces PDR 006 to keep a deck's first field a text field, and restates the rest unchanged.

## Decision

We will name a card, wherever it is shown compactly, by the value of its deck's first field, the deck's primary field.

We will let only a text field be a deck's first field: the deck's form offers text alone as the first field's type, and no move or removal on it brings a field of another type to the top.

We will mark the primary field on the deck's form with a line saying what it does, and the user changes it by moving another text field to the top. The form offers no other way to choose it.

We will show a card whose primary field is blank under a stand-in label that says so.

## Alternatives considered

### No marker, the first field naming the card unannounced

Rejected because the user who reorders fields is unaware of the consequence.

### A primary field chosen on the form apart from the order

Rejected because it adds a choice to every deck for what the order already says.

### Each place picking its own naming field, such as the first prompt shown

Rejected because a card's label can then change between its own attempts.

### A card named by its first text field, wherever that field stands

Rejected because the naming field would no longer simply be the first.

### A first field of any type

Rejected because the cards of a deck led by an image or audio would read alike in a list.

## Consequences

**Positive**

- The user learns on the deck's form which field names a card everywhere, and moves a text field to the top to change it.
- The user sees one card under one label in every list and summary, whatever a run asked of it.
- The user reads every card's name in words wherever cards are listed.

**Negative**

- The user whose telling content is not in the first field sees a less useful label until they reorder.
- The user cannot lead a card with an image or audio.

**Neutral**

- The user who leaves a card's first field blank finds it listed under the stand-in label.
