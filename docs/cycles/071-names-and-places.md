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

- [x]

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

- `npx vitest run src/test/wordBreak.test.ts src/test/nameWrap.test.ts` in `frontend/`: `Test Files 2 passed (2)`, `Tests 5 passed (5)`, among them `breaks inside itself by the rule on body in index.css`, which finds `overflow-wrap: break-word` in the `body` rule of `index.css`. With the declaration replaced by `margin: 0`, that case failed.
- `grep -rnE 'break-words|wrap-break-word' frontend/src/components frontend/src/pages` printed nothing, with exit status 1.
- In headless Chromium at 390 by 844, signed out of Clerk, as a guest and as a user, with every `name`, `deck_name`, `practice_name` and non-empty `value`, and every entry of `field_names`, rewritten to `Pseudopseudohypoparathyroidismpneumonoultramicroscopic`: the document's `scrollWidth` was 390 against a window of 390, and no text node outside `sr-only` had its right edge past the window or past its nearest bordered or clipping ancestor. This held on all 15 pages the line names, the run page counted before and after "Show answer", at default text sizes of 16px and 32px. The guest had 0 failures and the user 0 failures. The check is `/tmp/claude-1000/s/065010784403/scratchpad/071-T1/check.js`, with its output in `result-guest.txt` and `result-user.txt` and a screenshot of each page beside it. The user had no completed run among Home's recent runs, so their completed run's page and card sheet were read on run `e2ffa63d-757a-427d-8dc2-d8a5bce93ebe`.
- In the same check, with the run page's first prompt and first answer answered as `image`: at 16px, the chips measured 35 to 355 and 35 to 280 across, 50px and 70px high. At 32px they measured 69 to 321 and 69 to 175 across. The opened picture's surface lay at 16 to 374 across and 16 to 828 down at 16px, and at 32 to 358 across and 32 to 812 down at 32px. In each case the picture lay inside the surface and the title's right edge lay inside it as well. This held for the guest and for the user.
- In the same check, each name holding the word in a list stood on 2 lines, or on 0 where the clamp hid it entirely. As a guest, Home and All practices each held 9 such names, read `[2,2,0,2,2,2,2,2,2]`, and Your library held 2, read `[2,2]`. As a user, Home held 2, Your library 7 and All practices 3, all on 2 lines. Both text sizes gave the same counts.
- The account sheet, opened from the top bar's account button with `@clerk_react.js` answered by a stub that gives a signed-in user named with the word, and the word before `@example.com` as the email address:
  - At 16px, the name's right edge lay at 371 and the email's at 370, inside a sheet ending at 390. The circle and then the picture each measured 56 by 56.
  - At 32px, the name's right edge lay at 354 and the email's at 357. The circle and the picture each measured 112 by 112.
  - With `AccountSheet` as it stood before the task, all four failed: the name's right edge lay at 526 to 1167, and the circle at 16px shrank to 2 by 56.
  - The check is `/tmp/claude-1000/s/065010784403/scratchpad/071-T1/account.js`, with its output in `result-account.txt`.
- With the first deck answered as "Pseudopseudohypoparathyroidism notes", the deck's page broke the name "Pseudopseudohypop|arathyroidism notes" and Your library broke it "Pseudopseudohypopara|thyroidism notes". Drawing 22 breaks the deck's page and the library row at the same places. The same breaks held for the guest and the user. `/tmp/claude-1000/s/065010784403/scratchpad/071-T1/m22.png` shows drawing 22's two boards each beside the guest's screenshot. Drawing 22's underlined "Your library" belongs to T2.
- Tests removed:
  - `wraps to two lines and is shortened after that` in `DeckLine.test.tsx`, and `clamps the title and the subtitle to two lines, breaking an over-wide word, and never shortens meta` in `ListRow.test.tsx`, both whole: each asserted only classes, and no active record requires them.
  - From `HomeRunRow.test.tsx`'s `of an active run list each deck on a line, then its four counts, each beside its bar color's square`, and from `PracticeOverviewPage.test.tsx`'s `a row is the practice mark and name over its decks, with its circle`, the assertion of `line-clamp-2` with `break-words`, for the same reason.
- Test added but not named by the Done when: `reads each rule for body alone, in an at-rule too, and never a comment` in `wordBreak.test.ts`. It holds the reader the named case relies on, since a reader that missed the rule or found it in a comment would pass or fail that case wrongly.
- The reader counts a `body` rule inside an at-rule too, so moving the rule into `@layer base` keeps the promise and fails no test.
- `MediaChip` carries a comment on why its corner is 1.125rem rather than `rounded-full`, and `index.css`'s rule carries one saying a flex item that holds a name must still be able to shrink.
- `Breadcrumb`'s label is now `<span className="min-w-0">`, the span T2 underlines.

Close calls:

- [x] The edge check measures a text node against the outer edge of its bordered ancestor, border included, so a word that ran onto a border 1.5px wide would still pass. Every page's screenshot beside `/tmp/claude-1000/s/065010784403/scratchpad/071-T1/check.js` shows each word clear of its border. Settled: every block pads its words well clear of its border, so a word cannot stop within those 1.5px.
- [x] A name that `line-clamp-2` hides entirely, the third deck in a list's deck line, counted as standing on 0 lines and passed. Read `listLines` in `/tmp/claude-1000/s/065010784403/scratchpad/071-T1/check.js`. Settled: PDR 089 lets a list shorten a name once it has wrapped, and the names before it fill the two lines.
- [x] At 32px on a phone, an answer on the run page leaves its value about 106px beside the rating chip. A picture's chip whose field's name is one 54-letter word stands one letter to a line, 2258px high, where a text value of the same word in the same row stands about four letters to a line, 700px high. Both stay inside the window, and the narrow column predates the task. `/tmp/claude-1000/s/065010784403/scratchpad/071-T1/closecall-32.png` shows the picture's chip on the left and the text value on the right. Read the answer row in `RunCardView` in `frontend/src/pages/RunPage.tsx` and `MediaChip` in `frontend/src/components/run/FieldValue.tsx`. Settled: the engineer accepts it as it is; no screen lets a user make a picture field yet.

### T2 — Underlined places above a heading

**Status**

- [x]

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

- In headless Chromium at 390 by 844, signed out of Clerk, the completed run's page shows the row as drawing 23 does: "All practices › French from English" as a guest and "All practices › Commands: Basic" as a user, each name underlined 3px beneath its words, the mark before the second name and the "›" not underlined. On each name the computed `text-decoration-line` was `underline` and `text-decoration-color` `rgb(92, 102, 114)`, equal to the row's `--color-aside` of `#5c6672`; on each link, on the mark and on the "›" it was `none`. `/tmp/claude-1000/s/065010784403/scratchpad/071-T2/m23.png` shows drawing 23 beside the guest's page.
- With every `name`, `deck_name`, `practice_name` and non-empty `value`, and every entry of `field_names`, rewritten to `Floccinaucinihilipilificationantidisesta` through `page.route`, at default text sizes of 16px and 32px, as a guest and as a user: a deck's page, Your library, Edit card and the run page each had a `scrollWidth` of 390 against a window of 390. The row on a deck's page, a practice's page, the run page and a completed run's page underlined each place's name, by the same computed values as above, with 0 failures for either. At 32px the run page's practice name breaks inside the word and each of its lines is underlined, as `/tmp/claude-1000/s/065010784403/scratchpad/071-T2/guest-32-row-A-completed-run-s-page.png` shows. The check is `/tmp/claude-1000/s/065010784403/scratchpad/071-T2/check.js`, with its output in `result-guest.txt` and `result-user.txt` beside it. The user had no completed run among Home's recent runs, so their completed run's page was read on run `e2ffa63d-757a-427d-8dc2-d8a5bce93ebe`.
- No test added: the underline is a class no active record requires.

Close calls:

None.
