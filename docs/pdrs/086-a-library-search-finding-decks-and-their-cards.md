# PDR 086: A library search finding decks and their cards

## Status

Active

## Context

PDR 033 lists every deck in Your library as one list, and a deck's page lists its cards the same way. Until now nothing narrowed either list.

Flashy's owner, as a user, wants to find a deck in Your library, and sometimes wants to find a card without knowing which deck it is in. Finding such a card means trying several decks in a row.

The user already finds a deck by typing: in the boxes where a deck is picked on New practice and New card, and in All practices' filter. Each matches the typed letters against deck names, whatever their case.

A deck's row in Your library shows the deck's name, and a card on a deck's page shows its values. A deck's fields are named on neither.

PDR 064 has the browser's back return the user to the page as they left it, its filters included, and puts above a deck's page a link to Your library. Flashy opened from a home-screen icon on an iPhone shows no back.

All practices opened from the menu shows every practice, whatever its filter last held.

A list narrowed by something the user typed earlier, in a box they may not look at, hides part of what they have.

## Decision

We will give Your library and a deck's page each a search, and carry what the user types between them.

In Your library, typing leaves the decks whose names hold the typed letters, and the decks that hold a card whose values hold them. On a deck's page, typing leaves that deck's cards whose values hold the letters. The typed letters are marked wherever they are found.

The search matches a deck's name and a card's values, and nothing else.

The typed letters stay with the user as they move between Your library, a deck's page and a card's form by the links on those pages. Opening Your library from the menu, or going to any other place, drops them.

## Alternatives considered

### Decks found by their names alone

Rejected because a user cannot find a card without knowing its deck.

### Matching field names too

Rejected because a deck can match on a field name its row does not show.

### Cards listed in Your library under the decks

Rejected because the page becomes results of two kinds.

### A switch under the box between decks and cards

Rejected because the user must know to flip it before a card can be found.

### A search in the top bar on every page

Rejected because it is a second place doing the job of Your library's box.

### Each deck's page searching its own cards, with nothing carried

Rejected because the user must already know the deck.

### Every card shown on the deck's page, with the matches only marked

Rejected because the user scrolls a long deck looking for marks.

### No search

Rejected because the user reads down the whole list to find a deck.

### The typed letters carried one way only, into the deck

Rejected because a user with no back retypes for every deck they try.

### The typed letters kept until the user empties the box, wherever they go

Rejected because a user who comes back later finds part of their decks, with the reason in a box they may not look at.

## Consequences

**Positive**

- The user finds a deck in Your library by typing part of its name, and a card by typing part of what it holds, without knowing its deck.
- The user returns from a deck's page to their results, and tries the next deck without typing again, with or without a back button.

**Negative**

- The user looking for a card opens each deck that holds a match to see the cards.
- The user cannot find a deck by the name of one of its fields.

**Neutral**

- The user who opens Your library from the menu finds the whole list.
