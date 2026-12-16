# PDR 081: A practice's decks changed between its runs

## Status

Active

## Context

PDR 035 makes a practice the named set of decks the user chose, which they keep and run as many times as they like, with every run of it listed under it.

Until now a practice, once made, gave no way to add a deck to it or to take one off. A user who wants one deck out makes a second practice, which starts with no runs listed, and is left with two practices of near-equal names.

On New practice the user picks decks from a list, and each picked deck sits on a line with a cross that takes it off again. A practice's own form held only its name and the way to delete it.

PDR 051 gives every form where something can change a way to back out and a way to save.

PDR 080 keeps a run as it was when it started. PDR 038 gives a practice at most one active run.

During a run the user reads how many of its cards they have not yet met.

Today a deleted deck's cards leave an active run, and a card made during a run joins no run already started.

A practice whose last deck is deleted stays, with no decks, and cannot be started.

PDR 078 sets up one run in the start-run sheet, and everything in the sheet sets that run alone.

## Decision

We will let the user add a deck to a practice, and take a deck off it, after the practice is made.

The user changes a practice's decks on the practice's own form, with the picker they made the practice with, and nothing changes until they save.

While a practice has an active run, its decks cannot be changed, and the form says so.

A practice keeps at least one deck: its form cannot be saved with none.

## Alternatives considered

### A practice's decks fixed once it is made

Rejected because a user who wants one deck out makes a second practice, which starts with no runs listed, and is left with two practices of near-equal names.

### Taking a deck off only

Rejected because a user who makes a new deck on the same subject would still have to make a new practice to include it.

### Changing the decks on the practice's page, in place

Rejected because a slip takes a deck off at once, so each removal needs a question, and it adds controls above the practice's runs.

### Changing the decks in the start-run sheet

Rejected because everything else there sets one run, and this changes the practice for good.

### Changes allowed during a run, with the active run following them

Rejected because the counts the user reads during the run would jump in the middle of it.

### Changes allowed during a run, with a deck taken off leaving the active run and a deck added not joining it

Rejected because no reason can be given to a user for the difference.

### Changes allowed during a run, with the active run staying as started

Rejected because the run would keep asking a deck the practice no longer holds.

### The last deck's cross made unusable

Rejected because a user swapping a practice's only deck must add the new one first, and finds the cross dead until they do.

### A practice saved with no decks

Rejected because the practice would stay among the user's practices as a shell that cannot be started.

## Consequences

**Positive**

- The user keeps one practice as a subject grows or narrows, with its list of runs.
- The user changes a practice's decks with the picker they know, and backs out of a slip.
- The user's run in progress never changes under them.

**Negative**

- The user who wants other decks in a practice while a run of it is active finishes or ends that run first.

**Neutral**

- The user swaps a practice's decks in any order, and cannot save a practice with none.
