# PDR 072: One place in Flashy telling what others did

## Status

Active

## Context

PDR 069 shares one deck among several people, each able to change and delete its cards and its fields. A deletion takes every person's mastery of what is deleted, and a deck can be deleted or taken from a person, with their mastery of it.

PDR 070 has a person find an invitation to a deck in Flashy, and accept or decline it.

Flashy's owner wants everyone on a deck told when anyone changes it, and does not want notifications to flood. A person filling a deck changes many cards in one sitting.

A deleted card is on no page of the app. PDR 066 names a card by its deck's first field.

PDR 037 marks nothing as due, and PDR 085 has Home say nothing is waiting; neither ever tells the user they are behind. A number that grows while the user is away tells them so.

In Flashy, what the top bar opens pops over the page, and a main place sits in the menu. A list a person reads back through is longer than what pops over a page holds.

A line full of detail is hard to take in at a glance. The account of an hour's changes to a deck is the size of a page.

Within an hour, one person can change a card, change it again and delete it, and steps that undo each other leave nothing changed.

An app can also reach its user outside itself, by email or by a notification on their device.

## Decision

We will give Flashy one place, a main place of its own, that lists what other people have done that concerns the user: an invitation to a deck and its answer, a person joining or leaving a deck they share, a change to that deck's cards, fields or name, and a shared deck deleted or taken from them. What the user does themselves makes no line.

We will tell changes to a deck's cards and fields once an hour: at the end of each hour in which a shared deck changed, one line says that it changed and who changed it. Everything else is told as it happens.

We will list the lines by day, newest first, each short enough to take in at a glance: who did it, to which deck, and about when.

We will have each line open a page of its own that says in plain sentences what happened, names what was changed and deleted and who did it, and gives a way to the deck while the user still has it. An invitation is answered on its page.

The page for an hour's changes says where the deck ended up at the hour's end, for each person who changed it, not every step on the way.

We will mark a line the user has not yet seen, and show beside the way to this place, on every page, the number of decks that have such a line, never the number of lines or of changes. A line counts as seen once the user has opened the place.

We will send nothing outside Flashy.

## Alternatives considered

### A mark with no number

Rejected because it does not say how much is new.

### A number counting every change or every line

Rejected because it grows while the user is away and tells them they are behind.

### No separate place

Rejected because nothing would remain to tell a person that a shared deck was deleted or taken from them.

### A bell in the top bar leading to a page

Rejected because what the top bar opens pops over the page.

### A sheet from a bell

Rejected because a list people read back through needs a place of its own.

### A thread for each shared deck

Rejected because the page read as a list of decks.

### One line for each person and deck since the user last looked

Rejected because the list would not be a true timeline.

### Only what needs the user or costs them

Rejected because a person would learn of new cards only by opening the deck.

### The user picking what to be told

Rejected because it adds a settings screen before the place behaves well.

### Counts and names on the line

Rejected because a line full of detail is hard to take in at a glance.

### A sheet over the page for a line

Rejected because the account of an hour's changes is the size of a page.

### The deck's page in place of a page for the line

Rejected because it cannot show what was deleted or which cards changed.

### Every step in the order it happened

Rejected because steps that undid each other would bury the changes that remain.

## Consequences

**Positive**

- The user learns of an invitation, a change or an ending in one place inside Flashy.
- The user sees on every page how many decks have news, a number that never passes the decks they share or are invited to.
- The user reads who deleted what, by name, though a deleted card is on no other page.
- The user takes in each line at a glance, and opens it for the whole account.

**Negative**

- The user learns of a change to a shared deck up to an hour after it happened.
- The user who does not open Flashy is told nothing, since nothing reaches them outside it.
- The user reads what an hour's changes amount to, and never each step.

**Neutral**

- The user's own changes make no line for them.
- The user clears the number by opening the place.
