# PDR 088: The user's latest work first in every collection

## Status

Active

## Context

A user often adds or fixes several things in a row, checking each one before going on to the next.

PDR 099 puts a list's one add button, by default, in its toolbar, at the top of the list.

PDR 034 opens a card's form wherever the user meets the card, and lands a deck just made on its own page. PDR 042 lets the user edit a card during a run and from its summary. A thing is often added or edited away from the collection that shows it.

The user meets the same things in many collections: the lists in Your library, on a deck's page and on All practices, the filters that narrow a list, and the pickers inside forms.

PDR 033 leaves a deck nothing above it, and a deck holds cards. Adding, fixing or clearing out a deck's cards is work on that deck.

PDR 035 makes a practice a thing the user keeps for months and runs again and again. A practice has a name and its decks, which PDR 081 lets the user change between runs.

A practice listed by when it was made sinks below every practice made since, however often the user runs it.

PDR 038 gives a practice at most one active run, which the user continues whenever they like and can end at any card. A run may be started on one day, continued on others, and ended on another.

PDR 078 starts a new run of a practice only while none of its runs is active, so one practice's runs never overlap.

PDR 085 lists on Home the active runs of several practices at once, and makes the play button of one of them Home's main action.

The moment a run started says nothing of whether the user has been in it since. A run may have nothing rated yet, and a run ended early has an ending with no rating at that moment.

A change can reach many items at once. PDR 044 deletes a field with its value on every card of its deck.

Some collections have an explicit order of their own: a deck's fields, in the order the user sets, and a run's summary, in the order PDR 082 lets the user choose.

One order cannot put first both what the user changed most recently and what they practiced most recently.

PDR 045 gives every deck a mastery, the average of its cards' mastery, and none to a deck with no cards. PDR 046 shows it as a circle on a deck's row.

Flashy's owner, choosing decks on New practice, wants the list ordered by mastery: a user choosing what to practice looks for the decks they are least ready in. On New card the user often wants the deck they just made, which holds no cards.

PDR 086 gives Your library a search that finds a deck by its name. A library of a few decks, set out in sections by letter, would read as mostly headings.

PDR 047 put what the user changed most recently first in every collection, said in particulars what counts as a change, and let only a collection with an explicit order of its own keep it. This record replaces PDR 047 to say what the order is for, and to let a collection keep another order where that serves the user better.

## Decision

We will put first, in every collection the user meets, what the user worked on most recently, wherever they did the work, so what they just made or fixed is at the top wherever they look. The order holds from one visit to the next.

For a deck or a card, that is the user's most recent change to it, and a change to a deck's cards counts as a change to the deck. Practicing changes no deck or card.

For a run, it is the last thing the user did in the run. For a practice, it is the last thing the user did in any of its runs, and when it was made if it was never run. Changing the practice itself moves it nowhere.

A change that reaches many items at once moves none of them.

A collection may keep another order where that order serves what the user does there better.

## Alternatives considered

### Only what was added comes first, not what was edited

Rejected because a user who fixes a thing expects to find it at the top, as they do a thing just made.

### An edit moving an item only when made from the collection's own page

Rejected because a user who fixes a card during a run looks for it at the top of its deck as well.

### New things pinned to the top for one visit only

Rejected because the same collection would read in a different order from visit to visit.

### Oldest first, with the page moving to the new item and marking it

Rejected because it leaves the user at the bottom of the list, with the add button at the top.

### Practicing counted as a change to a deck or a card

Rejected because the order would mean both "I changed this" and "I practiced this", and a deck just fixed would sink below decks only practiced since.

### Deleting a card not counting toward its deck

Rejected because a deck just cleared of mistakes would stay where it was.

### Decks moved only by their own adding or editing

Rejected because the filters and pickers would show a different order from Your library.

### Filters ordered by change, with pickers left alphabetical

Rejected because a picker would keep showing the alphabetically first rows, not what the user just made.

### Alphabetical everywhere

Rejected because it hides what was just made in a long list.

### Runs by when the user started them

Rejected because a run continued today would stay below one started yesterday, and the run the user is in the middle of would not come first.

### Runs by when the user last rated a card in them

Rejected because a run with nothing rated would have no moment to order it by, and a run ended early would be placed apart from when it ended.

### Practices by when they were made

Rejected because the practice the user runs daily would sink below every practice made since.

### Practices by their most recent change

Rejected because changing a practice's decks would move it, and running it daily would not.

### Your library in sections by letter

Rejected because a deck just made lands wherever its letter stands, and a library of a few decks reads as mostly headings.

### A switch in Your library between the most recent first and A to Z

Rejected because the top of Your library would hold one more control before the first deck, and a deck is found by its name through the search.

### No collection in another order

Rejected because a user who set a collection's order themselves, or who chooses from it for a purpose, would find it in an order that does not serve them.

## Consequences

**Positive**

- The user who adds or edits several things in a row sees each one land at the top, right under the add button, without scrolling.
- The user meets one order for decks and cards, and finds the deck they just added cards to or fixed first in Your library and in every filter and picker ordered the same way.
- The user finds what they just changed among the first rows of a picker in the usual order, without typing.
- The user finds a collection in the same order from one visit to the next.
- The user finds the practice they last worked in at the top of their practices.
- The user finds the run they were last in first wherever runs are listed.

**Negative**

- The user sees a deck's cards reorder whenever one of them is fixed.
- The user who looks for a thing by its name in a filter or a picker finds it by when it was last changed, not alphabetically, until they type.
- The user meets some collections in another order, and learns each of those apart.

**Neutral**

- The user reads a deck's cards from the most recently added or edited.
- The user who renames a practice or changes its decks finds it where it was.
- The user who goes back to an old active run for a single card brings it, and its practice, to the top.
