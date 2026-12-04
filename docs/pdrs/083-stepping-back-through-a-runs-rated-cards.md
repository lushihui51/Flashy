# PDR 083: Stepping back through a run's rated cards

## Status

Active

## Context

PDR 055 has the user rate each answer of a card during a run, then move on to the next card. A card rated Again on a field returns later in the same run, so one card can have several attempts.

A user who met the run page wants to go back to the cards they rated, see what they did on each, and edit the card.

PDR 042 lets the user edit a card from the run page and from a card opened on a run's summary, so a mistake is fixed where it is noticed. A mistake noticed later in a run than its own card waits until the run ends, when the user may have forgotten it.

PDR 021 builds a card's mastery from the ratings the user gives. A rating has never been changeable once given.

PDR 043 opens a card from a run's summary once, with a mark for each attempt.

Flashy's owner wants no list of cards on the run page, only a way backward and a way forward.

A card past the current one has not been asked yet.

PDR 084 lets the user put the current card to the back of a run without rating it.

PDR 041 showed only the current card during a run and let no rated card be revisited, because a rated card could only be looked at. This record replaces that part of PDR 041 to let the user step back through the cards they rated, now that a card looked at can also be edited, and PDR 082 replaces the rest.

## Decision

We will let the user, during a run, go back to any card they have already rated in it, read it as they rated it, and edit it.

The user steps backward and forward one card at a time, through the cards in the order they met them, up to the current card. A card that came back after Again shows once for each attempt.

A rating once given cannot be changed.

No card past the current one shows before the current one is rated or put to the back.

## Alternatives considered

### No going back

Rejected because a mistake noticed during a run waits until the run ends, when the user may have forgotten it.

### Going back to the last rated card only

Rejected because a mistake noticed any later still waits for the summary.

### A list of the cards rated so far, each opening as a card opens from the summary

Rejected because the owner wants no list on the run page.

### Both a step back and a list

Rejected for the same reason.

### A card shown once, with a mark for each attempt

Rejected because stepping back would then no longer retrace what the user met.

## Consequences

**Positive**

- The user fixes a card's mistake during the run, at the moment they notice it.
- The user retraces a run card by card, each as they met it, and returns the same way.

**Negative**

- The user who misrated a card cannot go back and change the rating.
- The user who wants a card far back steps through every card between.

**Neutral**

- The user sees a card that came back once for each time they met it.
