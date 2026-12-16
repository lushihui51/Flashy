# PDR 071: Only names shown between people sharing a deck

## Status

Active

## Context

PDR 069 shares one deck among the people its owner chooses, and keeps each person's mastery, practices and runs their own.

PDR 070 has the owner type a person's email address to invite them, and has the invitation say who invites.

PDR 072 tells each person on a shared deck what the others did to it, and names who did it.

A person's name, email address and picture come from their sign-in. Until a deck could be shared, Flashy showed them only in that person's own account.

PDR 062 has a page say what Flashy keeps about a person and who else holds it, and claim nothing beyond what Flashy does.

An invitation sent to a mistyped address reaches a stranger.

The owner knows the address of each person they invited. The other people on a deck may not know each other's addresses.

Flashy has no name a user chooses for themselves.

## Decision

We will show the people sharing a deck each other's names, as each person's sign-in gives it, wherever Flashy names one person to another.

We will show every person who has a deck whose it is and who else has it.

We will show a person's email address to no one but the owner who typed it to invite them, and a person's picture to no one.

We will show no person another's mastery, practices or runs.

## Alternatives considered

### A name and a picture

Rejected because a mistyped invitation would show the owner's picture to a stranger.

### An address only

Rejected because people on one deck would learn each other's addresses.

### A name each user chooses

Rejected because every user would have to choose one, and it would not tell a receiver who is inviting them.

### A list of a deck's people that only the owner sees

Rejected because Flashy names the same people anyway, when it tells what each did to the deck.

## Consequences

**Positive**

- The user sharing a deck is known to the others by the name their sign-in gives.
- The user knows who else has a deck they share, and whose it is.
- The user's address is seen only by an owner who already typed it, and their picture by no one.
- The user's mastery, practices and runs are seen by no one else.

**Negative**

- The user cannot choose the name the others see.
- The user who is not a deck's owner cannot tell apart two people on it who share a name.

**Neutral**

- The user who owns a deck sees, beside each person on it, the address they typed for them.
