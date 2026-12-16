# PDR 065: One type per field: text, image or audio

## Status

Active

## Context

A card holds one value for each field of its deck. Today every value is text: a deck's form asks for each field's type and offers "Text" alone.

The people Flashy is given to need a card to hold an image and audio as well as words, such as a word beside its picture and its pronunciation.

PDR 034 gives a deck's form the deck's name and its fields, which are set when the deck is made and changed rarely.

PDR 055 shows a card in a run as a prompt side above an answer side, and has the user rate each answer field on its own. PDR 021 gives each field of a card a mastery of its own, built from the ratings given to it, and counts every field of a deck in its cards' mastery.

A value that mixed words, images and audio would differ from card to card. A field that holds one type of value says what every card holds in it.

An image or a sound kept with a card apart from its fields would sit on neither side of the card, where a run could neither ask it nor rate it.

A field whose type changed after its cards held values would be left with values of the type it had before.

PDR 044 lets the user take a field out of a deck only by deleting it, with its value on every card and its mastery.

## Decision

We will give every field of a deck one type, text, image or audio, and every card of the deck holds a value of that type in that field.

We will have the user choose a field's type on the deck's form when they add the field, and keep it from then on. A saved field's type cannot be changed; the user who chose the wrong type deletes the field and adds another.

We will treat a field of any type alike: it sits on the prompt side or the answer side, and is asked, rated and counted in mastery as a text field is.

## Alternatives considered

### Any value mixing words, images and audio

Rejected because a card's name and a row's size would vary card by card, and a field would promise nothing about what it holds.

### An image or audio attached to the card apart from its fields

Rejected because it could never be asked or rated.

### A type changeable until a card holds a value

Rejected because the same choice would be open on some fields and shut on others.

### A type changeable always, clearing the field

Rejected because a loss across the whole deck would sit behind a small control.

## Consequences

**Positive**

- The user puts an image or audio on either side of a card, and has it asked, rated and counted in mastery as text is.
- The user chooses a field's type once, where they set the deck's fields.
- The user finds every value of a field to be of the type the field shows.

**Negative**

- The user who chose the wrong type for a field deletes it, with whatever it held, and adds another.
- The user cannot put words and an image in one value.

**Neutral**

- The user who wants a card to hold words, an image and a sound gives its deck a field for each.
