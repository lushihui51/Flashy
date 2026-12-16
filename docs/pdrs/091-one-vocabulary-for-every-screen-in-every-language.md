# PDR 091: One vocabulary for every screen, in every language

## Status

Active

## Context

A user of Flashy names things to themselves by the words the screens show them. A word learned on one screen travels to the next.

The user meets both halves of the app in one sitting: they make a deck and its cards in Your library, then practice them.

Screens are written one at a time. Before Flashy kept one reference for its words, a thing was started with "New", "Add" or "Create" by the screen, one verb was spelled two ways, and some words named nothing the user could see, such as a browser tab titled "frontend" and a failed save answering in a name from the code.

A word chosen for one screen can fit that screen exactly. A word shared by every screen may fit one screen less well, but the user meets it everywhere and never has to ask whether two words mean one thing.

Flashy's owner holds that people who do not speak English may use Flashy. What a user types, a deck's name and a card's values, is in whatever language they type, and a person who does not read English cannot read the app around their own decks.

A person who reads only one language has no other to fall back on when a word in it is wrong, and most people who meet a wrong word leave without reporting it.

Flashy's owner reads Chinese, and the owner's partner reads Korean.

PDR 092 decides which language a person meets.

PDR 001 kept one reference for the app's words and wrote them in American English alone. This record replaces PDR 001 to write every word in each language Flashy has, and restates the rest unchanged.

## Decision

We will keep one reference, docs/vocabulary.md, that gives the word for each concept the app shows and for each act on it, and says how words are joined when a screen names a thing by the places it belongs to. We will use those words wherever the user meets the concept or the act named. Only words the reference gives appear on a screen of Flashy's own; a name from the code never does. We will write every word such a screen shows in each language Flashy has, and its English in American English.

We will let a language's words reach users only once a person who reads that language has read them on the screens.

A word changes in the reference, not here.

## Alternatives considered

### Words chosen by each screen

Rejected because a user carries words between screens, and whoever writes a new sentence needs one place to look.

### Two word sets, one for the library and one for practice

Rejected because the user crosses both in one sitting, and the seam between them is where words would differ.

### The words inside this record

Rejected because a word changes more often than the decision to have one word for each thing, and every change would supersede this record.

### Two kinds of English at once

Rejected because the same word would then be spelled two ways on two screens.

### English only

Rejected because a person who does not read English cannot read the app around their own decks.

### A language's words shown as written, and fixed when someone reports them

Rejected because a user may meet a button that says the wrong thing or a page that promises what Flashy did not mean, and most leave without reporting it.

### A reader checking only the pages of plain words

Rejected because a user may still meet a wrong word on a button or a heading.

## Consequences

**Positive**

- The user finds the same act under the same word on every screen.
- The user meets every new sentence in words they already know from other screens.
- The user never meets a name from the code on a screen.
- The user who does not read English reads every screen in their own language, when Flashy has it.
- The user reading Flashy in a language other than English meets words a reader of that language has passed.

**Negative**

- The user meets a word chosen to fit every screen, which may fit the screen in front of them less well than a word of its own.
- The user waits for a new or changed word until a reader of each language has read it.

**Neutral**

- The user reads American spelling on every screen shown in English, whatever English they write themselves.
