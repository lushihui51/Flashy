# PDR 099: Header actions and each list's own add button

## Status

Active

## Context

A page that shows a thing offers two kinds of act: acts on the thing itself, such as editing it, deleting it or starting a run of it, and acts that add to a list the page shows. Your library lists decks, a deck's page lists its cards, All practices lists practices, and a practice's page lists its runs.

A list is empty before the user adds to it, and the user adds to a list most often when it is empty.

A list is at other moments still loading or failed to load, and a list narrowed by filters can be empty while the list itself is not. PDR 031 puts a sentence in the place of content that will not load.

Where a page shows its lists on tabs, it shows one list at a time, and a button outside the tabs is seen whichever tab is open.

A button in the same place whether the list is empty or full is found by habit. A button inside the empty list's sentence is beside the words that invite it, and gone once the list has one thing.

Most pages that list things are headed by the list itself. There the list has a toolbar row at its head, holding its label and its add button, and while it is empty it shows the one sentence the vocabulary gives every empty list.

Not every list stands that way. PDR 095 shows a user every AI assistant connected to their library, on a page of settings, where the list is short and stands under a heading and a line that invites the user to let an assistant build decks with them. Every user starts with none connected.

A sentence saying a list is empty, set directly under words that invite the user to fill it, says what the page already shows.

PDR 003 put a thing's acts in its page's header and a list's add button in its toolbar row, showed every empty list as its sentence alone, and said each in particulars. This record replaces PDR 003 to say what those places are for, with the toolbar row and the empty list's sentence as the usual way, so that a list may depart from them where they do not suit its page.

## Decision

We will put what the user can do to the thing a page shows in the page's header, and what adds to a list the page shows with that list, so the user reads what a button acts on from where it sits.

We will make what adds to a list one labeled button, and keep it there whether the list is empty, full, still loading or failed to load, so the user finds it by habit. By default it sits in a toolbar row at the head of the list, beside the list's label, and a page that is itself one list has its header as that row. Where a toolbar row does not suit the page, the button may sit elsewhere with the list.

We will let the user tell an empty list from one that is still loading or failed to load. By default an empty list shows its sentence alone, and it may go without the sentence where the words over it already say as much.

We will have a list emptied by filters offer to clear them.

## Alternatives considered

### A header "+" that switches meaning with the open tab

Rejected because the user must guess what it adds.

### Every action in the header

Rejected because it hides whether a button acts on the thing or on one of its lists.

### The button both in the toolbar and in the empty state

Rejected because it shows two identical buttons with nothing between them.

### The button in the empty state only, with the toolbar hidden while the list is empty

Rejected because the button moves depending on the count.

### The empty list's sentence on every list, with no other way

Rejected because under words that already invite the user to fill the list, it says flatly what the page already shows.

### The other ways named one by one in this record

Rejected because each new list that departs from the usual way would then replace the record, while what the places are for stays the same.

## Consequences

**Positive**

- The user reads what a button acts on from where it sits: the header for the thing, with a list for that list.
- The user finds one button that adds to each list, there whether the list is empty or full.
- The user tells an empty list from one that is still loading or failed.
- The user meets no flat sentence under words that already invite them.

**Negative**

- The user who reads an empty list's sentence looks up, past any column headers, to find the button that fills it.
- The user meets a list's add button in its toolbar row on most pages and elsewhere on some, and learns each of those apart.

**Neutral**

- The user finds the add button of a page that is itself one list in its header.
- The user meets some empty lists with no sentence of their own.
