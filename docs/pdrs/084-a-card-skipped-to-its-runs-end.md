# PDR 084: A card skipped to its run's end

## Status

Active

## Context

PDR 055 has the user rate each answer of a run's card, then move on to the next card. PDR 038 lets the user end a run at any card. Until now these were the only ways past a card.

A user who met the run page wants to put a card to the back, so that they are tested on it later.

PDR 021 builds a card's mastery from the ratings the user gives. A user who is not ready for a card rates it Again to get past it, and Flashy then holds that they failed it.

A card rated Again comes back after a few other cards.

Each card of a run is passed, failed, retrying or not yet seen.

A user who has seen a card's answer meets the card again with the answer fresh in mind.

On the last card of a run, nothing is left to come before a card put back.

## Decision

We will let the user, during a run, put the current card to the back without rating it, to meet it again later in the same run. Putting a card back changes nothing about the user's mastery, and the card still counts as unseen.

A card put back goes to the very end of the run as the run stands then, after every card still to come. A card that comes back later can be placed behind it.

A card can be put back only until its answer is shown, and any number of times, but not while it is the only card left in the run.

## Alternatives considered

### No putting back

Rejected because a user not ready for a card rates it Again to get past, and Flashy then holds that they failed it.

### Dropping the card from the run

Rejected because the user wants to be tested on it later, not to lose it.

### A card put back returning after a few other cards, as a card rated Again does

Rejected because the user may be no readier for it, and put it back again and again.

### A place chosen by chance among the cards still to come

Rejected because the user cannot tell when the card returns.

### Putting a card back after its answer is shown

Rejected because a user who has seen the answer meets the card again with it fresh in mind, and rates it higher than they know it.

### Each card put back once only

Rejected because a user still not ready for the card is back to rating it Again without trying.

### The last card put back, shown again at once

Rejected because nothing seems to happen, and the user may think the app is stuck.

### The last card put back ending the run

Rejected because a press out of habit loses the run's last card, and cannot be undone.

## Consequences

**Positive**

- The user moves past a card they are not ready for and meets it later in the run, with nothing counted against them.
- The user who puts a card back has the rest of the run, as it stands, before meeting it again.
- The user's mastery is never moved by a card they did not try.

**Negative**

- The user who has seen a card's answer cannot put the card back, and rates it.
- The user on a run's last card cannot put it off, and rates it or ends the run.

**Neutral**

- The user puts the same card off as often as other cards remain.
