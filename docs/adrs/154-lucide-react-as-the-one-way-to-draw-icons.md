# ADR 154: lucide-react as the one way to draw icons

## Status

Active

## Context

The frontend is a React app (ADR 004) that draws icons throughout its shell and its pages, for navigation, actions and status.

What an icon library costs the bundle depends on how it is imported: an icon imported by name is tree-shaken with the rest, while a lookup through a record of every icon ships the whole set, about 1700 icons, however many are used.

The menu's block "About & Privacy" is to carry a shield holding an "i" with a foot, among the menu's other icons. `lucide-react` 1.21.0 has no such icon.

`lucide-react` exports `createLucideIcon`, which makes an icon of the type its own icons have from a list of shapes. An icon made with it takes its size, its stroke and its hiding from speech from the library, and the menu's items take an icon of that type.

The marks in `frontend/src/components/ui/` are drawn by hand as SVG components, and ADR 121 says nothing of them.

ADR 121 drew every icon from `lucide-react`. An icon the library lacks cannot be drawn so, and this record restates ADR 121 with a way to make one.

## Decision

We will draw every icon through `lucide-react`. An icon the library has is imported by name, so that the bundle carries only the icons used, and never through its `icons` record. An icon the library lacks is made from shapes of our own with its `createLucideIcon`.

## Alternatives considered

### The `icons` record for dynamic lookup

Rejected because it ships every icon whatever is used.

### The library's nearest icon in place of one it lacks

Rejected because the menu would not carry the shield it is to carry.

### An SVG component drawn by hand for an icon the library lacks

Rejected because it would repeat the size, the stroke and the hiding from speech that the icons beside it take from the library, and the menu's items would need a wider type.

## Consequences

**Positive**

- The developer ships only the icons used.
- The developer who changes the size or the stroke of the menu's icons changes one of our own with them.

**Negative**

- The developer swapping the library touches every importing file, and makes each icon of our own again.
- The developer keeps the shapes of an icon of our own by hand, so a shape the library redraws does not reach it.

**Neutral**

- The developer finds the marks in `frontend/src/components/ui/` still drawn by hand, since this record speaks of icons alone.
