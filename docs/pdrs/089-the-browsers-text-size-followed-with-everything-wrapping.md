# PDR 089: The browser's text size followed, with everything wrapping

## Status

Active

## Context

A user reads every screen of Flashy, and some users need larger text than the app's own size to read it comfortably.

A browser lets its user set a default text size once, for every site they visit. A browser also lets its user zoom a page, which enlarges everything on it and narrows the room the page has, as if the screen were smaller.

PDR 052 shows every page on a wide screen in one column about one and a half times as wide as a phone's screen, so a zoomed page has little more room across than a phone gives.

PDR 090 draws nearly everything a user can open or act on as a white block with an outline and a shadow, so a word that can be tapped sits inside a block drawn around it. A block drawn for one size of text holds a longer label only if it grows with the text.

Larger text takes more room, so a screen holds fewer rows of it, and a row holds fewer words across.

Before Flashy wrapped what its rows hold, at the largest text size on a phone some buttons ran past the edge of the screen and the whole page scrolled sideways, filters cut their words short, and a row's title was shortened to a few characters, so several rows looked alike.

What lies past the edge of a screen stays unseen until the user swipes to it.

A long name given every line it needs makes its row tower over the rows around it.

A name or a heading can hold one word wider than its whole line. Such a word cannot both stay whole and stay on the page: it breaks inside itself, or the page scrolls sideways, or part of it is cut off. Today such a word breaks inside itself, in a heading and in a list.

A hyphen put where a word breaks is a mark the user did not type.

PDR 050 had everything follow the browser's text size and wrap, and had a name or a heading break only between words. This record replaces PDR 050 to say what a word wider than its line does, and restates the rest unchanged.

## Decision

We will have Flashy follow the text size the user has set in their browser. Everything on a screen grows together with it: the words, the blocks around them, the rows and the buttons.

When what a row holds is wider than the screen, the row wraps it onto further lines, and nothing on a page scrolls sideways. A name or a heading breaks only between words, but for a word wider than its whole line, which breaks inside itself where the line ends.

We will shorten a name only in a list, once it has wrapped, and never on its own page.

## Alternatives considered

### The browser's text size followed by the words only

Rejected because a longer label spills out of a block drawn for smaller text.

### The browser's text size ignored

Rejected because it sends the user who needs larger text to the browser's zoom, which narrows the page.

### Some text following the browser's size and some not

Rejected because one screen shows two sizes of text with no reason for the difference.

### Each row scrolling sideways on its own

Rejected because what is past the edge stays unseen until the user swipes.

### Shrinking what a row holds to fit

Rejected because it undoes the text size the user chose.

### Never shortening a name in a list

Rejected because one long name makes its row tower over the list.

### A word wider than its line kept whole, with the page scrolling sideways

Rejected because the word's end stays out of view until the user swipes.

### A word wider than its line kept whole on one line and cut short

Rejected because on the name's own page the user can never read all of it.

### A word wider than its line broken with a hyphen at the break

Rejected because it shows a mark the user did not type.

## Consequences

**Positive**

- The user who needs larger text sets it once, in their browser, and meets the whole app at that size.
- The user reads one size of text on a screen, and every block holds its words at that size.
- The user finds every control on screen at any text size, with nothing to swipe to.
- The user reads every name whole on its own page, one that holds a very long word included, and no name makes a page scroll sideways.

**Negative**

- The user who has set larger text sees fewer rows on each screen.
- The user who has set larger text reads a long name in a list only in part.

**Neutral**

- The user who has set larger text sees rows grow taller as their contents wrap.
- The user sees a word wider than its line broken where the line ends, with no hyphen.
