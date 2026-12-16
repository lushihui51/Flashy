# PDR 079: Runs of every card or the least ready

## Status

Active

## Context

After a run, a user wants a next step. PDR 037 leaves to the user what to practice and when, and every run is started by the user.

PDR 021 gives each card a mastery that says how ready the user is to recall it, so the least ready cards are the ones to practice next.

Until now a run showed its practice's decks one after another, and in each deck the cards never practiced first, then the least ready first. The user who met it got a practice's cards in the same order every run, and does not want the order to help them remember.

Until now a completed run's page showed how many of its cards had each kind of change in mastery, and the user could choose one or more of these counts and start a run of exactly their cards. Flashy's owner, as a user, never chooses the cards to practice again by how they moved: the cards that need practice are the least ready ones, not the ones that went up or down.

PDR 078 sets up every run in the start-run sheet, which opens as the practice's last run was set.

PDR 038 lets the user end a run at any card, so a run ended early reaches only the cards that came first.

A run can hold fewer cards than its practice: one that asks a set number of the least ready cards, and one the user ended early.

The owner wants two choices of which cards a run asks, and no row of suggested amounts.

PDR 040 let a next run ask the whole practice, or the cards the user chose by counts on a completed run's summary. This record replaces PDR 040, with PDR 078, to let a run ask every card or the least ready of them, in either of two orders, and PDR 082 takes the counts off the summary.

## Decision

We will let a run ask every card of its practice, or the least ready of them, as many as the user sets. We will suggest no amount, and the number cannot be more than the cards the run could ask.

We will let a run ask its cards in one of two orders: least ready first, one deck after another, or shuffled, which mixes every card of every deck afresh each run. A practice never run starts with every card, least ready first.

We will offer no way to choose a run's cards by how they moved in an earlier run.

We will have every run say how many of its practice's cards it practiced, whether it practiced all of them or some.

## Alternatives considered

### Shuffling inside each deck, with the decks still one after another

Rejected because a run ended early would never reach the last deck.

### An order chosen for each deck of a practice

Rejected because it is one more thing to set per deck, and the decks would still come in a fixed order.

### Always shuffling

Rejected because a run ended early would no longer reach the least ready cards first.

### Least ready first alone

Rejected because the order itself helps the user remember.

### The order set on New practice

Rejected because the user would set up what they can already run, before seeing the practice.

### Amounts suggested as a quarter and a half of the cards, with a third choice to type a number

Rejected because the owner wants no extra row and no suggestions.

### A run of the cards chosen by how they moved in the last run

Rejected because choosing cards by how they moved is pointless to the owner: the cards that need practice are the least ready ones.

### Nothing saying how many cards a run practiced

Rejected because the user would open a run expecting the whole practice.

### A count only on a run of fewer cards than its practice

Rejected because a run with no count would mean "all" only once the user had learned it.

### A word instead of a count

Rejected because a run both narrowed and ended early would need two.

## Consequences

**Positive**

- The user asks for exactly as many of their least ready cards as they want, whichever decks hold them.
- The user who chooses shuffled meets a practice's cards in a new order every run.
- The user who keeps least ready first still reaches their least ready cards first in a run they end early.
- The user reads how much of its practice any run covered.

**Negative**

- The user cannot practice again exactly the cards that slipped in one run.
- The user who chooses shuffled and ends a run early may not have reached their least ready cards.
- The user is never offered an amount, and types their own.

**Neutral**

- The user sees a count of cards on every run, on runs of the whole practice too.
