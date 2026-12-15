# PDR 096: An assistant's work counted as its user's

## Status

Active

## Context

PDR 095 lets a user connect an AI assistant to their library and set how far it goes, and has it do nothing there that its user could not do. What an assistant makes or changes sits in the library beside what the user made by hand.

Flashy's owner holds that once a user gives an assistant permission, anything it does counts as the user.

PDR 088 puts first in every collection what the user worked on most recently, wherever they did the work. A user who asks an assistant for a deck looks for it next in Your library. Until now no record said whether an assistant's change is its user's work.

PDR 072 tells each person on a shared deck what the others did to it and who did it, and makes no line for a user out of what they do themselves. PDR 071 has the people sharing a deck know each other by the name their sign-in gives. The other people on a deck know the user, and none of them connected the user's assistant.

PDR 077 puts a mark of its kind beside the name of every deck, field, practice and run. A mark for what an assistant made would be one more on a row.

## Decision

We will count whatever a connected assistant does in a library as done by its user, everywhere in Flashy, for the user and for the people they share a deck with.

We will put nothing on a deck or a card that says an assistant made or changed it.

## Alternatives considered

### An assistant's changes kept apart from the user's, moving nothing in their lists

Rejected because a deck an assistant just made lands as the oldest, and the user hunts for it.

### A mark on what an assistant made

Rejected because it is one more mark on a row, and the user asked for what was made.

## Consequences

**Positive**

- The user finds a deck or a card an assistant just made or changed at the top of their lists, as they find their own change.
- The user reads every row as before, with no further mark to learn.

**Negative**

- The user cannot tell from a deck or a card whether they or an assistant made or changed it.
- The user on a shared deck reads the change another person's assistant made as that person's own.
- The user answers under their own name, to the people they share a deck with, for what their assistant did to it.

**Neutral**

- The user is told nothing in Flashy of what their own assistant did, as they are told nothing of what they did themselves.
