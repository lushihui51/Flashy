# ADR 155: One inherited rule for breaking over-wide words

## Status

Active

## Context

PDR 089 has a line break between words wherever it can, shows every name whole on its own page, and lets nothing on a page scroll sideways.

A name or a heading can hold one word wider than its whole line. Such a word is to break inside itself, where the line ends, and every other word is to break only between words.

Components are styled with Tailwind's utility classes, applied directly in them (ADR 005). The class that breaks such a word stands on 33 lines of the components and pages, and is missing from headings, those of Home, Your library and Settings among them.

A scan of the source cannot tell which element holds a name.

`overflow-wrap` is inherited, and in Chromium it reached a heading and a button from an ancestor. Every page, dialog and sheet is drawn inside `body`.

An element that inherits the rule and one that writes it as a class look the same on screen. A class on some elements leaves the next developer to ask whether the others need it.

A flex item wider than its room overflows unless it may shrink, with the rule or with the class.

`overflow-wrap: anywhere` breaks the same word, and also lets its element shrink below the word. A field's value and Flashy's address carry it, as the class `wrap-anywhere`.

jsdom does no layout (ADR 017), so no component test sees a word run past the edge of the screen.

## Decision

We will break a word wider than its line by one rule that everything inherits, `overflow-wrap: break-word` on `body` in `frontend/src/index.css`. No component repeats the rule in a class. A test fails when the rule leaves `index.css`.

## Alternatives considered

### The class on each element that holds a name or a heading

Rejected because the next one that lacks it runs past the screen with nothing failing.

### The class on each element, held by a source scan

Rejected because a scan cannot tell which element holds a name.

### `overflow-wrap: anywhere` on `body`

Rejected because a row would squeeze a word apart where it can wrap what is beside it.

## Consequences

**Positive**

- The user reads the whole of a long word on every page, dialog and sheet, whoever wrote the element that holds it.
- The developer who adds a name or a heading writes nothing for a long word.

**Negative**

- The developer lets a flex item that holds a name shrink, and one that cannot runs past the screen with nothing failing.
- The developer who later takes the rule off `body` finds by eye every element that can hold a name, since no class marks them.
- The developer checks in a browser that a word breaks, since the test sees only that the rule stands.

**Neutral**

- The developer still finds `wrap-anywhere` on an element that is to shrink below a word.
