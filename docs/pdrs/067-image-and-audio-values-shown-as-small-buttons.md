# PDR 067: Image and audio values shown as small buttons

## Status

Active

## Context

PDR 065 gives every field of a deck one type, text, image or audio, and lets a field of any type sit on a card's prompt side or its answer side.

A card's values show in several places outside the card's form: on the run page, on a card opened from a run's summary, and on a deck's page. On a deck's page a card is one block that opens the card's form where it is pressed.

PDR 055 shows a card in a run as a prompt zone above an answer zone, and keeps every answer hidden until one action shows them all.

A run is used on a phone held upright, where a card's main action sits below its zones. An image shown in its place makes a card as tall as the image, and a tall image takes the answers and the main action off the screen.

An image shown as a small square cannot be read until it is opened.

PDR 052 shows a picture opened from a card as large as the window allows.

A phone is often used where sound is unwelcome. A browser silences a sound that starts without a press on some pages.

A player with a bar to move along a sound takes a line of its own on a card, and most sounds on a card are a word or a phrase long.

## Decision

We will show an image or audio value, wherever a card's values show outside the card's form, as a small button in the value's place, so a card is the same height whatever it holds.

A press on an image's button opens the image as large as the window allows.

A press on an audio's button plays the sound from its start, and a second press, or the sound reaching its end, stops it, ready to be played again. Audio never plays by itself.

An image or audio asked as an answer stays hidden like any answer until the user shows the answers.

The button looks and works the same in every place it shows.

## Alternatives considered

### The image in its place, held to a set height

Rejected because the card's height would still change with the image.

### The image in its place at full size

Rejected because a tall image pushes the answers and the main action off the screen.

### A small square of the image

Rejected because it cannot be read until pressed.

### Audio that plays by itself

Rejected because it speaks unasked, and browsers silence it on some cards.

### A player with a bar

Rejected because it puts a line on every card for a control most sounds never need.

### A mark and a word with nothing to press, on a deck's page

Rejected because seeing or hearing the value would take opening the card's form.

## Consequences

**Positive**

- The user meets every card at the same height whatever image it holds, with its answers and its main action in view.
- The user hears a card's audio only when they press for it.
- The user finds an image and audio looking and working the same wherever a card's values show.

**Negative**

- The user sees no image until they press its button, on every card that has one.
- The user who wants a card's sound each time they meet it presses for it each time.

**Neutral**

- The user sees a card with audio laid out like a card with an image.
