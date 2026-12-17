# 071 — Names and places

Waits for: 069, for the `dimming` utility on the files the two share, `frontend/src/components/run/FieldValue.tsx`, `frontend/src/components/run/RunBreakdown.tsx`, `frontend/src/components/ui/PickerCombobox.tsx` and `frontend/src/index.css`; 070, no interface of it, sharing `frontend/src/index.css`.

Canvas: https://claude.ai/artifact/QYkGjphzpLZvEcf3XycJcQ

## Goal

Outcome: A user reads every name and heading whole on its own page, and sees each place above a heading as underlined words they can press.

Scope: The cycle has one inherited rule break a word wider than its line, in place of a class on each element, lets the elements that hold a name shrink where they cannot today, and underlines each place in the row above a page's heading. A list still shortens a name after two lines. The engineer does nothing before it is built.

Judgement: The engineer makes a deck whose name is one word of 40 letters, with a field named by another, and opens the deck's page, Your library, Edit card and a run on it at a phone's width, at the browser's usual text size of 16px and at 32px, set in the browser's font settings. Each long word breaks where its line ends and nothing scrolls sideways. On the deck's page, a practice's page, the run page and a completed run's page, each place in the row above the heading is underlined in the row's grey, the underline running under the name alone.

## Records

- PDR 089: The browser's text size followed, with everything wrapping
- PDR 090: A default block for whatever can be tapped
- ADR 155: One inherited rule for breaking over-wide words

## Tasks

### T1 — One rule for over-wide words

**Status**

- [ ]

**Goal**

A word wider than its line breaks where the line ends on every page, dialog and sheet, by one rule no component repeats.

**Dependencies**

None.

**Files**

- `frontend/src/index.css`
- `frontend/src/test/wordBreak.test.ts` (new)
- `frontend/src/components/library/CardList.tsx`
- `frontend/src/components/library/CardStandaloneForm.tsx`
- `frontend/src/components/library/FieldAssignmentBoard.tsx`
- `frontend/src/components/practice/DeckLine.tsx`
- `frontend/src/components/practice/DeckLine.test.tsx`
- `frontend/src/components/run/FieldValue.tsx`
- `frontend/src/components/run/HomeRunRow.tsx`
- `frontend/src/components/run/HomeRunRow.test.tsx`
- `frontend/src/components/run/RunBreakdown.tsx`
- `frontend/src/components/run/RunRow.tsx`
- `frontend/src/components/settings/AssistantBlock.tsx`
- `frontend/src/components/shell/AccountSheet.tsx`
- `frontend/src/components/ui/Breadcrumb.tsx`
- `frontend/src/components/ui/ListRow.tsx`
- `frontend/src/components/ui/ListRow.test.tsx`
- `frontend/src/components/ui/PickerCombobox.tsx`
- `frontend/src/pages/DeckBoardPage.tsx`
- `frontend/src/pages/DeckDetailPage.tsx`
- `frontend/src/pages/PracticeCreatePage.tsx`
- `frontend/src/pages/PracticeDetailsPage.tsx`
- `frontend/src/pages/PracticeOverviewPage.tsx`
- `frontend/src/pages/PracticeOverviewPage.test.tsx`
- `frontend/src/pages/RunPage.tsx`

**Details**

- A word of a name or a heading that is wider than its whole line must break inside itself, where the line ends. Every other word must still break only between words. (decided)
- The rule must be `overflow-wrap: break-word` on `body` in `frontend/src/index.css`, and no component may repeat it in a class (ADR 155). The file has no `body` rule today: add a plain one, outside any `@layer`. Both of Tailwind's names for it, `break-words` and `wrap-break-word`, leave every component and page.
- `wrap-anywhere` must stay on a field's value in `FieldValue` and on Flashy's address in `ConnectSheet` (ADR 155).
- `frontend/src/test/wordBreak.test.ts` must fail when the rule leaves `index.css` (ADR 155). It reads the file's text, since jsdom does no layout.
- A flex item that holds a name must be able to shrink, or the word runs past the screen with the rule in place. Two places cannot today. In `MediaChip` in `FieldValue.tsx`, the chip that opens a picture or a recording holds its field's name as bare text at a fixed height, and the surface a picture opens on keeps its title's full width. In `AccountSheet`, the box that holds the user's name and email address has no `min-w-0`.
- For the chip: the name in a `<span>` with `min-w-0`, the icon `shrink-0`, and the button `min-h-9 max-w-full py-1 text-left` in place of `h-9`. A corner of 1.125rem in place of `rounded-full` keeps a one-line chip as it looks today and a two-line chip from closing on its words. For the surface: `min-w-0`. For `AccountSheet`: `min-w-0` on the box, and `shrink-0` on the picture and on the empty circle that stands in for it, or a long name squeezes them.
- Every other element that loses the class keeps its other classes, `line-clamp-2` and `min-w-0` among them.
- Four tests assert the class, always in one assertion with `line-clamp-2`: `DeckLine.test.tsx`, `HomeRunRow.test.tsx`, `ListRow.test.tsx` and `PracticeOverviewPage.test.tsx`. No active record requires either class, so each such assertion must go. Two cases hold nothing else and must go whole: `wraps to two lines and is shortened after that` in `DeckLine.test.tsx`, and the case in `ListRow.test.tsx` that clamps the title and the subtitle, whose last line asserts the absence of a class. No new test may assert a class.
- Drawing 22 shows a name of one over-wide word on a deck's page and in Your library.

**Out of scope**

- The underlined place above the heading in drawing 22: T2.
- A hyphen at the break: never; it shows a mark the user did not type.
- `overflow-wrap: anywhere` on `body`: never (ADR 155).
- One shared component for a name in a list or for a page's heading: an unsettled decision.
- Any change to a name's two lines in a list: never; `line-clamp-2` stays.

**Done when**

- `npx vitest run src/test/wordBreak.test.ts src/test/nameWrap.test.ts` in `frontend/` passes, the first with a case that finds `overflow-wrap: break-word` in the `body` rule of `index.css`.
- `grep -rnE 'break-words|wrap-break-word' frontend/src/components frontend/src/pages` prints nothing.
- In headless Chromium at 390 by 844, with every `name`, `deck_name`, `practice_name` and `value` that is not null or empty, and every entry of `field_names`, in the API's answers rewritten to one word of 54 letters through Playwright's `page.route`, the document's `scrollWidth` is no more than the window's width, and the right edge of every text node but those in an `sr-only` element lies within the window and within its nearest ancestor that draws a border, by any class, or clips what overflows it, on Home, Your library, All practices, New practice, a practice's page, Edit practice, a deck's board, a deck's page, Edit deck, Edit card, the run page before and after "Show answer", a completed run's page, a card's sheet and Settings. The same holds with Chromium's default text size at 32px.
- In the same check, with the `type` of a field on the run page answered as `image`, the chip and the opened picture stay inside the window at both text sizes.
- In the same check, every name of a deck or a practice in a list on Home, Your library and All practices stands on no more than two lines, at both text sizes.
- In headless Chromium at 390 by 844, at default text sizes of 16px and 32px, with the app's module `@clerk_react.js` answered through `page.route` by a stub whose `useUser` gives a signed-in user, the account sheet opens from the top bar. With the stub's name one word of 54 letters and its email address that word before `@example.com`, the right edge of both lies within the sheet, and the circle that stands in for a picture, then a picture given as `imageUrl`, each measures as wide as it is high.
- Screenshots at 390 by 844 of a deck's page and of Your library, with a deck's name answered as "Pseudopseudohypoparathyroidism notes" through `page.route`, break the word where drawing 22 does.

**Debrief**

None.

### T2 — Underlined places above a heading

**Status**

- [ ]

**Goal**

Each place in the row above a page's heading reads as something to press.

**Dependencies**

- T1: `Breadcrumb` with no `break-words`, its words broken by the rule on `body`.

**Files**

- `frontend/src/components/ui/Breadcrumb.tsx`

**Details**

- Each place in the row above a page's heading must be drawn as underlined words, in the row's grey. The underline must run under the place's name only, not under a mark before it or the "›" between places. (decided)
- Drawing 23 shows the row on a completed run's page. The underline stands 3px beneath the words, `underline-offset-3`, as `InlineLink` draws a link in a sentence.
- The class goes on the `<span>` that holds the place's label, so that neither the icon nor the gap before the label is underlined.

**Out of scope**

- A heavier weight or ink for a place's name: never; the row keeps its grey and its weight.
- A link anywhere but in this row: never in this cycle.

**Done when**

- In headless Chromium at 390 by 844, a screenshot of a completed run's page shows the row as drawing 23 does, with the underline under each name alone and under neither the mark before it nor the "›", and the computed color of the underline equals the row's `--color-aside`.
- In headless Chromium, the cycle's Judgement holds: with the same parts of the API's answers rewritten to one word of 40 letters, a deck's page, Your library, Edit card and the run page have no sideways scroll at default text sizes of 16px and 32px, and the row on a deck's page, a practice's page, the run page and a completed run's page underlines each place's name.

**Debrief**

None.
