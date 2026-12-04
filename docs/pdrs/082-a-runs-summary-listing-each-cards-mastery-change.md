# PDR 082: A run's summary listing each card's mastery change

## Status

Active

## Context

PDR 055 has the user rate each answer of a card during a run and move on. A rating cannot be changed once given. A card rated Again on a field returns later in the same run, so one card can have several attempts.

A completed run's ratings cannot change.

PDR 044 has a deleted field leave every run that showed or asked it.

The user deletes a card from its own form, and a deleted card's values and mastery are gone with it.

At the end of a run, a user wants to know what it did to how ready they are: which cards rose, which fell, and by how much. They tell a card that improved a lot from one that improved and from one that did not change. How many tries a card took matters little to them.

PDR 021 gives each card one mastery, saying how ready the user is to recall it, which changes only when they practice.

A run can hold many cards. In a single list, the few that slipped can sit several screens down.

Flashy's owner, as a user, chooses what to practice again by how ready each card is, not by how it moved in one run, and does not read counts of how cards moved. PDR 079 lets a run ask the least ready cards of its practice, as many as the user sets, whichever decks hold them.

PDR 035 makes a practice a thing the user keeps and runs many times, each run with its own cards and ratings. A practice's page lists its runs.

PDR 038 lets the user end a run before its last card, leaving cards it never reached.

PDR 041 decided this summary, and showed with it how many of the listed cards had each kind of change, as counts the user could choose to narrow the list. It also showed only the current card during a run. This record replaces PDR 041 to take the counts away, and restates the rest of the summary unchanged. PDR 083 replaces what PDR 041 said of a run's rated cards.

## Decision

We will make a completed run's page its summary, and turn the run page into it, in place, when the run ends. A practice's page holds no summary, and leads to each run's.

We will list once in the summary every card the run reached that the user has not since deleted, with its mastery after the run and its change in mastery as one of five kinds: up a lot, up, no change, down, or down a lot. A row shows no number, and nothing about how many attempts the card took or whether it passed.

We will show no count of how the run's cards moved, and nothing of how each deck did in the run. The list always shows every card.

We will let the user order the list by mastery, the least ready card first, which is the default; by gains, the biggest rise first; or by drops, the biggest fall first.

## Alternatives considered

### A summary at the end of a run that differs from the one its page shows later

Rejected because two views of the same facts drift apart.

### The latest run's summary on the practice's page

Rejected because the summary would stand in two places, and it would push the practice's runs down its page.

### Four tabs by outcome as the summary's structure

Rejected because it answers what happened but not what it did to mastery.

### A row per attempt

Rejected because it fills the list with one card's retries.

### A deleted card kept in the summaries of the runs that reached it

Rejected because its row would show a card that no longer exists, and a deleted card and a deleted field would leave a run in two different ways.

### The change as a number

Rejected because a change of a point or two tells the user little, and the kinds of change are what they tell apart.

### A badge for how many tries a card took

Rejected because how many tries a card took matters little to the user.

### Counts of how the cards moved, as plain figures

Rejected because the owner, as a user, does not read them.

### The counts as pickers that narrow the list

Rejected because choosing cards by how they moved is pointless to the owner, as a user.

### One line naming only what moved

Rejected because it is a new kind of line for something the owner does not read.

### Each deck's mastery beside it on the run's page

Rejected because it shows how ready the deck is today, not what this run did, on a page about one run.

### Counts of rises and falls for each deck

Rejected because the owner does not read such counts.

### The cards that went well folded into one line

Rejected because it hides most of the run.

### Leading with what went wrong

Rejected because it turns a good run into a list of misses.

### Ordering by mastery with the most ready card first

Rejected because it puts first the card that least needs practice.

### Gains as the default order

Rejected because the least ready card, the one to practice next, would not come first.

## Consequences

**Positive**

- The user sees at a glance which cards rose and which fell, and by how much.
- The user reads a shorter page, with nothing on it asking them to choose cards by how they moved.
- The user sees the least ready card first, the one to practice next.
- The user reads the same summary at the end of a run and whenever they come back to it.
- The user finds every run's summary on its own page, reached from its practice's page.

**Negative**

- The user who wants the cards that slipped brings them to the top by ordering the list, and reads no count of them.
- The user cannot read an exact change off a row, and two changes of one kind look the same.
- The user who wants a card's retries finds them only by opening the card.
- The user who wants the latest summary from a practice's page opens its run first.
- The user who deletes a card loses what past runs recorded about it.

**Neutral**

- The user who ends a run early finds only the cards it reached in its summary.
- The user finds no run that still shows a card they deleted.
