# PDR 068: A value's box growing to hold every line

## Status

Active

## Context

A card holds one value for each field of its deck, and the user types each text value into a box on the card's form.

Today each box is one line high. A value longer than its box is cut at the box's edge, with nothing showing that more lies past it, and how the rest is reached differs by device. A user who met New card typed a definition longer than its box, swiped sideways over the box on a phone to reach the rest, and the line stayed where it was.

PDR 089 wraps what a row holds onto further lines and lets nothing on a page scroll sideways.

Today Enter in a value's box saves the card, and a value holds no line break. A value such as a short list or a few steps is several lines long.

Users add many cards in one sitting on a wide screen, from a keyboard, where saving a card with one key is the quick way to the next.

In the apps a user knows for writing messages, Enter sends and Shift+Enter starts a new line.

A phone's on-screen keyboard has one Enter key and no Shift+Enter. PDR 051 keeps a form's Create or Save in a bar at the foot of the screen, a thumb away from that keyboard.

A value shows in full in some places, and on one line in others, as a card's name does in a list.

## Decision

We will show every value whole in the card's form: a value longer than its box wraps onto further lines, and the box grows to hold all of it.

We will let a value hold line breaks. A line break shows as typed wherever the value shows in full, and as a space where a value shows on one line.

From a keyboard, Enter saves the card and Shift+Enter starts a new line in the value. On a phone's on-screen keyboard, the Enter key starts a new line, and the form's button saves the card.

## Alternatives considered

### One line the user moves along

Rejected because the end of a long value stays hidden, and how to reach it differs by device.

### One line opened to full height only while the user types in it

Rejected because a long value can be read only by pressing into it, and the form jumps as boxes open and close.

### A box that grows to a few lines and then scrolls inside

Rejected because past the limit part of the value is hidden again.

### Enter always starting a new line, with only the button saving

Rejected because a user adding many cards from a keyboard loses the quick way to save.

### A value that never holds a line break

Rejected because a value cannot be a short list or a few steps.

### Enter starting a new line and Ctrl+Enter saving

Rejected because it is unlike the apps a user knows, where Enter sends and Shift+Enter starts a new line.

## Consequences

**Positive**

- The user sees every word of every value in the card's form, on any device, with nothing to swipe.
- The user writes a value of several lines on any device.
- The user adding many cards from a keyboard still saves each card with one key.

**Negative**

- The user whose cards hold long values scrolls a longer form.
- The user at a keyboard who presses Enter meaning a new line saves the card instead.

**Neutral**

- The user on a phone saves a card with the form's button, never from the keyboard.
