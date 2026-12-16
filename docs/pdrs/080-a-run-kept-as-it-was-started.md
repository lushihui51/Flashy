# PDR 080: A run kept as it was started

## Status

Active

## Context

PDR 035 makes each go through a practice a run of it. PDR 038 gives a practice at most one active run, which the user continues whenever they like, so a run can stay active for days.

PDR 078 sets up a run in the start-run sheet as it starts: which cards it asks, their order, and each deck's configuration.

A run goes card by card. A configuration changed in the middle of a run would ask its first cards one way and its last another, and its summary would speak of two ways of asking.

What a run draws on changes while it is active and after it ends. A deck can sit in several practices, and PDR 069 lets several people change it. PDR 042 lets the user edit a card during a run. Cards are made and deleted, and PDR 081 lets the user add a deck to a practice and take one off.

A deleted card no longer exists to be shown. PDR 044 deletes a field with its place in every run that showed or asked it. A deck taken off a practice still exists, with its cards.

During a run the user reads how many of its cards they have not yet met. PDR 079 lets a run ask a set number of the least ready cards.

Today a run asks the cards its decks held when it started, and until now no record said so of an active run.

PDR 039 had a run ask each deck as its configuration stood when the run started, to its end. This record replaces that part of PDR 039 to say the same of everything a run was set by, and of its cards and its decks, and PDR 078 replaces the rest.

## Decision

We will keep a run as it was when it started, to its end and after it: it asks the cards its decks held then, set up as its start-run sheet stood then.

A card made after a run started waits for the next run.

What is deleted leaves the run: a deleted card is gone from it, and so are a deleted deck's cards.

Changing a practice's decks changes nothing in the runs it already has, completed or active. A deck added brings no card into them, and a deck taken off takes none out.

## Alternatives considered

### A card made during a run joining it as unseen

Rejected because the count of unseen cards would rise in the middle of a run, a run of a set number of least ready cards would grow past its number, and on a shared deck another person's new cards would land in the user's run.

### No card made or deleted while a run is active

Rejected because a user who meets a wrong card in a run could not delete it, and a deck in several practices or shared almost always has a run active.

### Old runs counting an added deck's cards as not reached

Rejected because a run the user finished would read as if they had stopped early.

### A deck taken off a practice leaving its completed runs, as a deleted deck does

Rejected because the user would lose those cards' rows in old summaries though the deck and its cards still exist.

### Every run that asked a deck deleted when the deck is taken off

Rejected because it takes far more than deleting the deck does.

## Consequences

**Positive**

- The user in a run meets no card they did not start with, and never one that has been deleted.
- The user finds an old run's page as it was: its cards, its count and how it was set up.

**Negative**

- The user who makes a card during a run meets it only in the next run.
- The user who wants a run asked differently partway through ends it and starts another.

**Neutral**

- The user can read on an old run's page the name of a deck its practice no longer holds.
- The user who starts a run again from an old run's page gets the practice as it is now.
