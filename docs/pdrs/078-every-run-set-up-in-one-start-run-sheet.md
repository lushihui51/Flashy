# PDR 078: Every run set up in one start-run sheet

## Status

Active

## Context

PDR 008 lays a deck's fields out on a board: which are left out, which every card shows on its prompt side or its answer side, which are drawn at random, and how many. That layout is the deck's configuration.

PDR 035 makes a practice a set of decks the user keeps and runs many times. Most users ask a deck one way at a time. Some ask one deck several ways, such as with its sides swapped.

PDR 079 lets a run ask every card of its practice or the least ready of them, in one of two orders. So a run can be set by three things: which cards it asks, their order, and each deck's configuration.

A new run is started in several places: on a practice's page, on a completed run's page, and on Home, where PDR 085 lists runs.

Until now a practice's page listed each of its decks on a line that opened the deck's board. Flashy's owner, as a user, found a run's settings drawn as a section of a practice's page and of a completed run's page a mess, and holds that a run's settings belong where the run starts. Settings on a page are in view the whole time the page is, and take effect only at the moment a run starts.

PDR 052 opens a sheet from the foot of the screen, over the page the user is on.

A setting kept where the user does not see it is used again unseen.

A board for twelve fields fills more than a phone screen.

PDR 038 gives a practice at most one active run, and has starting the practice continue it.

PDR 080 keeps a run as it was set when it started, to its end and after it.

A practice the user runs every day is usually set the same way each time.

PDR 039 made a deck's configuration a part of its practice, set from the practice's page between runs. PDR 040 started a next run from a completed run's page, by the practice's configurations as they stood. This record replaces both to set everything a run can be set by in one sheet, wherever a run is started, and restates from them what still holds of where a run starts and where its settings live. PDR 079 restates which cards a run asks, and PDR 080 that a run keeps how it was set.

## Decision

We will make a deck's configuration a part of a practice, never a thing of its own: it has no name, and it is made with its practice, kept with it and gone with it.

We will set up a run where it is started. Wherever the user starts a new run, a sheet opens first, the start-run sheet, which holds everything a run can be set by: which cards it asks, their order, and each deck's configuration. The sheet's main action starts the run, and no page holds a run's settings.

We will open the start-run sheet as the practice's last run was set. For a practice never run, it opens already set, with a configuration for every deck, so the user can start the run before touching a board.

We will let the user start a next run of a practice from a completed run's page, as from the practice's own page. Every run started is a run of the same practice, kept under it.

Continuing an active run opens no sheet. While a practice has an active run, we will start no new run of it, and tell the user so; the active run is gone on with only by continuing it.

We will let the user read from a completed run's page how that run was set up, without changing it.

## Alternatives considered

### Configurations as things of their own, named and chosen for each practice

Rejected because every user meets a kind to make, name and choose on every practice, for the sake of users who ask one deck several ways.

### One configuration per deck, kept like its fields

Rejected because a deck could then be asked only one way, short of a second copy of it and its cards.

### Configurations fixed for every run of a practice

Rejected because the user who swaps a deck's sides would keep one practice for each way of asking.

### Settings set on New practice

Rejected because the user would set up what they can already run, before seeing the practice.

### Settings in a section of the practice's page and of a completed run's page

Rejected because the pages carry controls that matter only at the moment a run starts.

### A whole page for starting a run

Rejected because the user leaves the page they were on for what is a quick choice.

### A run started from Home at once, with the practice's last settings

Rejected because the app would then start runs in two ways, and a user on Home could not choose which cards to ask.

### The sheet from one of Home's ways to start a run and not from the other

Rejected because it is one more exception to learn.

### A next run started only from the practice's page

Rejected because the user who has just finished would leave the run's page to do it.

### A next run that continues the active run when there is one

Rejected because the user cannot tell from the button what it will do.

### A next run that ends the active run

Rejected because the user who meant to continue it would lose their place.

### Nothing showing how a completed run was set up

Rejected because the user would have to work it out card by card.

## Consequences

**Positive**

- The user meets a run's settings at the one moment they take effect.
- The user learns one thing, that starting a run always shows the start-run sheet, and sets a run up from wherever they start it.
- The user makes a first practice without making a configuration, and starts its first run without touching a board.
- The user never loses an active run by starting again.
- The user reads how any completed run was set up.

**Negative**

- The user who runs a practice the same way every time passes the start-run sheet at every start.
- The user who wants one deck asked two ways at once makes two practices of it.
- The user with an active run finishes or ends it before starting again.

**Neutral**

- The user sets how a deck is asked from the practice it is in, never from the deck.
- The user finds one button to start a run on a practice's page and on a completed run's page, and no settings on either.
