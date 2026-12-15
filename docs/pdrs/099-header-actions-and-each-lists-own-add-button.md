# PDR 099: Header actions and each list's own add button

## Status

Active

## Context

A page that shows a thing offers two kinds of act: acts on the thing itself, such as editing or deleting it, and acts that add to a list the page shows. Your library lists decks, a deck's page lists its cards, All practices lists practices, and a practice's page lists its runs.

A list is empty before the user adds to it, and the user adds to a list most often when it is empty.

A list is at other moments still loading or failed to load, and a list narrowed by filters can be empty while the list itself is not. PDR 031 puts a sentence in the place of content that will not load.

Where a page shows its lists on tabs, it shows one list at a time, and a button outside the tabs is seen whichever tab is open.

A button in the same place whether the list is empty or full is found by habit. A button inside the empty list's sentence is beside the words that invite it, and gone once the list has one thing.

The vocabulary gives every empty list one sentence, which says that there are none of its things yet. The sentence tells the user that the list is empty, and not still loading or failed.

Not every list is added to on its page. PDR 095 shows a user every AI assistant connected to their library, and PDR 097 has connecting start in the assistant, outside Flashy, with Flashy telling how. So the page that lists a user's assistants holds no button that adds one, and every user starts with none connected.

Over that list stands a line that invites the user to let an assistant build decks with them. A sentence saying a list is empty, set directly under words that invite the user to fill it, says what the page already shows.

PDR 003 put a thing's acts in its page's header and a list's add button in its toolbar row, and showed every empty list as its sentence alone. This record replaces PDR 003 to let an empty list go without its sentence where inviting words already stand over it, and restates the rest unchanged.

## Decision

We will put what the user can do to the thing a page shows in the page's header.

We will put what adds to a list the page shows inside that list, as the one labeled button in the list's toolbar row. The toolbar row, its button and label included, stays whether the list is empty, still loading or failed to load. A page that is itself one list has its header as that list's toolbar.

We will show an empty list as its sentence alone. Where words that invite the user to fill the list stand directly over it, the empty list shows no sentence of its own.

We will have a list emptied by filters offer to clear them.

We will put no icon-only button whose meaning depends on the open tab on any page.

## Alternatives considered

### A header "+" that switches meaning with the open tab

Rejected because the user must guess what it adds.

### The button both in the toolbar and in the empty state

Rejected because it shows two identical buttons with nothing between them.

### The button in the empty state only, with the toolbar hidden while the list is empty

Rejected because the button moves depending on the count.

### Every action in the header

Rejected because it hides whether a button acts on the thing or on one of its lists.

### An empty list's sentence under words that already invite the user to fill it

Rejected because it says flatly what the page already shows, right under the words that invite.

## Consequences

**Positive**

- The user reads a button's scope from where it sits: the header for the thing, inside a list for that list.
- The user finds one add button per list, in the same place whether the list is empty or full.
- The user sees a list's label and count while it is empty, above the sentence that says so.
- The user who has filled nothing yet reads, over a list that invites them, one inviting line and no flat sentence beneath it.

**Negative**

- The user who reads an empty list's sentence looks up, past any column headers, to find the button that fills it.

**Neutral**

- The user finds the add button of a page that is itself one list in its header, the one place where the two rules meet.
- The user meets some empty lists with no sentence of their own, and reads that they are empty from the words above them.
