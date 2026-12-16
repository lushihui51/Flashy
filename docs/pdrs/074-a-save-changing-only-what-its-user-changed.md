# PDR 074: A save changing only what its user changed

## Status

Active

## Context

PDR 069 lets several people change one deck's cards and fields. Flashy's owner and their partner would each fill in their own fields of the same card.

PDR 034 gives a deck and a card each a form of its own. A form is filled in and then saved, and a card's form shows every value of the card.

One card's form, or one deck's form, can be open in two places at once: with two people, or with one user who has Flashy open on two devices.

A save that writes the whole form writes back, with what its user changed, every value they left alone, as it stood when the form opened.

PDR 031 answers a save that fails with a sentence beside the control, and keeps what the user typed for them to try again.

## Decision

When a user saves a card's form or a deck's form, we will change only what that user changed on it. What another save changed meanwhile in the rest of the card or the deck stays.

Where two saves changed the same thing, the later save stands.

The same holds whoever made the two saves: two people, or one user on two devices.

## Alternatives considered

### The later save replacing the whole card

Rejected because a save would silently wipe what another person had just added to a different field.

### Refusing the later save

Rejected because a person would redo their change for a clash that touched nothing of theirs.

### Changes appearing as they are typed

Rejected because a form that is saved does not need it.

## Consequences

**Positive**

- The user who works on a card at the same time as another person keeps their work, and so does the other, unless both changed the very same thing.
- The user is never refused a save over a change that touched nothing of theirs.

**Negative**

- The user whose change to a value is followed by another save of that same value finds the later one in its place.

**Neutral**

- The user does not see another person's changes appear in a form while they fill it in.
