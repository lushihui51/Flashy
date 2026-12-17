# ADR 154: lucide-react as the default for uniform icons

## Status

Active

## Context

The frontend is a React app (ADR 004) that draws icons throughout its shell and its pages, for navigation, actions and status.

Icons stand beside one another, and one drawn in another size, stroke or style looks out of place among the rest. The app's icons are to look like one set.

`lucide-react` draws all its icons in one style.

No library has every icon an app comes to need. The menu's block "About & Privacy" is to carry a shield holding an "i" with a foot, and `lucide-react` 1.21.0 has no such icon.

An icon drawn outside the library can be made to match the library's, by the library's own means or by hand.

What an icon library costs the bundle depends on how it is imported: an icon imported by name is tree-shaken with the rest, while a lookup through a record of every icon ships the whole set, about 1700 icons, however many are used.

ADR 121 drew every icon from `lucide-react`, with no exception, and did not say what for. The app needs an icon the library lacks, so this record restates ADR 121 with the look as the aim and the library as the default.

## Decision

We will keep the app's icons looking like one set. By default, we draw an icon with `lucide-react`. Where the library does not serve, an icon may be drawn another way, as long as it looks as if it belongs with the rest.

We will ship only the icons the app uses.

## Alternatives considered

### Every icon from `lucide-react`, with no exception

Rejected because the app could not show an icon the library lacks.

### One named way to make an icon the library lacks

Rejected because the first icon that way does not suit would replace this record, while what the record is for stays the same.

### No default, with each icon drawn from wherever suits it

Rejected because each icon would have to be matched to the rest by eye.

### The library's `icons` record, to look an icon up by its name

Rejected because it ships every icon whatever is used.

## Consequences

**Positive**

- The user sees an icon the library lacks stand among the rest as one of them.
- The developer knows where to look first for an icon, and is free to look elsewhere when the library does not serve.

**Negative**

- The developer judges by eye whether an icon drawn another way belongs with the rest, and nothing fails when it does not.
- The developer swapping the library touches every importing file.

**Neutral**

- The developer can find icons drawn in more than one way.
