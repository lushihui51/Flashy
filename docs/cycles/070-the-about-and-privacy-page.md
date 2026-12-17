# 070 — The About & Privacy page

Waits for: 069, no interface of it; the two share `frontend/src/index.css` and `frontend/src/components/shell/SideDrawer.tsx`.

Canvas: https://claude.ai/artifact/P7XFEnfMgKTp1AexrqXaKG

## Goal

Outcome: A person reaches About and Privacy from one block of the menu, and switches between them at the top of the page it opens.

Scope: The cycle puts the two pages under one route that draws a switch above them, and puts one block, "About & Privacy", at the menu's foot in place of "About" and "Privacy". It keeps both addresses, and each page's words, heading and tab title. The engineer does nothing before it is built.

Judgement: From Your library, the engineer opens the menu and sees "About & Privacy", with a shield holding an "i", above "Settings". The block opens About. They switch to Privacy and back several times by press and by keyboard, and one press of the browser's back returns them to Your library. On Privacy they open the menu, see the block drawn as the open page's, press it and land on About. They check it logged in and logged out.

## Records

- PDR 090: A default block for whatever can be tapped
- ADR 154: lucide-react as the default for uniform icons

## Tasks

### T1 — The switch between About and Privacy

**Status**

- [x]

**Goal**

A person on About or on Privacy sees both names at the top of the page, with the one they are reading marked, and moves to the other with one press.

**Dependencies**

None.

**Files**

- `frontend/src/index.css`
- `frontend/src/App.tsx`
- `frontend/src/pages/AboutPrivacyPage.tsx` (new)
- `frontend/src/pages/AboutPrivacyPage.test.tsx` (new)
- `docs/vocabulary.md`

**Details**

- `/about` and `/privacy` must stay the addresses of the two halves, and both routes must sit under one parent route that draws the switch above them. (decided)
- The switch must be two links, each replacing the current entry of the browser's history. (decided)
- The switch must be a pale grey track across the top of the page, with the chosen half white, drawn with no outline and no shadow. Each page must keep its own heading beneath it. (decided)
- The pale grey fill must be written once, as one utility in `frontend/src/index.css` that draws `--color-line` at half strength, and the switch's track must write that utility. (decided)
- The utility is `@utility pale-fill`, with the one declaration `background-color: color-mix(in oklab, var(--color-line) 50%, transparent);`.
- The parent route's element is the new page, which draws the switch and an `Outlet`, inside the route that holds `FailedPage` as its error element:

```tsx
export default function AboutPrivacyPage(): ReactNode;
```

```tsx
<Route element={<AboutPrivacyPage />}>
  <Route path="/about" element={<AboutPage />} />
  <Route path="/privacy" element={<PrivacyPage />} />
</Route>
```

- Drawing 53 shows the switch on both halves. At 390 by 844 the track is 358 by 44 at 16px from the column's sides and 16px beneath the header, fully rounded, with 4px of padding and 4px between the halves; each half is 36 high and fully rounded, its name centred at `text-body`, 600, on a 20px line, in ink on white when chosen and in `--color-aside` on the track when not; and each page's heading starts 20px beneath the track.
- Drawing 53 binds how the switch looks. Its markup calls the track a list of tabs, and the halves are links all the same.
- `AboutPage` and `PrivacyPage` need no change: each already pads 16px above its heading, so the switch's own box adds the last 4px.
- `NavLink` with `replace` gives each link `aria-current="page"` at its own address. The links must go in a `<nav>` with no spoken name of its own. (decided)
- In `docs/vocabulary.md`, the row "The page that says what Flashy is" must read, under Where, `the switch at the top of the page "About & Privacy" opens; its heading`, and, under Code, `` `AboutPage`; `/about` ``.
- In `docs/vocabulary.md`, the row "The page that says what Flashy keeps about a person" must read, under Where, `the switch at the top of the page "About & Privacy" opens; its heading`, and, under Code, `` `PrivacyPage`; `/privacy` ``.
- Both rows leave the side menu out from this task on, although the menu keeps its two blocks until T2 replaces them.
- No row gains `AboutPrivacyPage`: it is the frame of the two pages, whose rows stand as given here.

**Out of scope**

- The menu's block "About & Privacy", which opens this page: T2. Until then the menu keeps "About" and "Privacy".
- Privacy's first sentence as drawing 53 writes it, with "[your name]": never; the page keeps "Jaden Lu".
- The deck's box on Edit card filled with `pale-fill`: a later cycle.
- `Tabs` in `frontend/src/components/ui/Tabs.tsx`, the app's block-drawn tabs, changed or used here: never; the switch is links and no block.

**Done when**

- `npx vitest run src/pages/AboutPrivacyPage.test.tsx src/pages/AboutPage.test.tsx src/pages/PrivacyPage.test.tsx src/App.test.tsx` in `frontend/` passes, with these cases among them, each mounting `appRoutes` from `src/App`: `shows the switch above About at /about and above Privacy at /privacy, with the open half marked`; `keeps focus on the pressed half`; and `replaces the history entry at each switch, so back leaves the page`.
- In headless Chromium, from `/library` to `/about` by the menu, then three switches, one press of the browser's back shows `/library`.
- In headless Chromium at 390 by 844, the boxes of the track, its halves and the heading measure as Details gives them on both halves, and screenshots of both match drawing 53 but for what Out of scope names.
- In headless Chromium at 1440 by 900, the track spans the page's column less 16px at each side.

**Debrief**

- `npx vitest run src/pages/AboutPrivacyPage.test.tsx src/pages/AboutPage.test.tsx src/pages/PrivacyPage.test.tsx src/App.test.tsx` in `frontend/`: `Test Files 4 passed (4)`, `Tests 14 passed (14)`, the three named cases among them, each mounting `appRoutes` on a memory router. With the links' `replace` taken out, `replaces the history entry at each switch, so back leaves the page` failed; with the switch keyed on the address, so it is drawn afresh at each switch, `keeps focus on the pressed half` failed. In jsdom the entry before `/about` is `/nowhere`, whose page fetches nothing; the browser check below covers Your library.
- In headless Chromium, signed out of Clerk, as a guest and as a user, at 390 by 844 and at 1440 by 900: from `/library`, "Open menu" then "About" showed `/about` with `history.length` 3; three presses on the switch, to Privacy, About and Privacy, left `history.length` at 3, each with focus on the half pressed; one `goBack()` showed `/library`, its heading "Your library", 4 passes of 4. On the same pages, Tab then Enter from "About" showed Privacy, and Shift+Tab then Enter showed About, focus staying on the half pressed. The check is `/tmp/claude-1000/s/065010784403/scratchpad/070-T1/check.js`, its output `result-guest.txt` and `result-user.txt` beside it. The view was switched to a user's for it and back to a guest's after.
- In the same check at 390 by 844, on both halves and both viewers: the track measured x 16, width 358, height 44, its top 16px beneath the header's bottom (82 under a user's 66px header, 120 under a guest's 104px header with the example banner), radius full, padding 4px, gap 4px, no border and no shadow, its fill computed `oklab(0.886865 -0.00212163 -0.012026 / 0.5)`; each half 173 by 36 at x 20 and x 197, radius full, 15px, 600, a 20px line, its name centred; the open half `rgb(255, 255, 255)` behind `rgb(23, 33, 43)` and `aria-current="page"`, the other transparent with `rgb(92, 102, 114)` and no `aria-current`; the heading's top 20px beneath the track's bottom. `/tmp/claude-1000/s/065010784403/scratchpad/070-T1/about-user-390x844.png` and `/tmp/claude-1000/s/065010784403/scratchpad/070-T1/privacy-user-390x844.png` match drawing 53's two screens but for the header's "Log in" where the drawing has the account's circle, and Privacy's first sentence, as Out of scope names; the guest's screenshots beside them differ from the user's only by the banner and the place it pushes everything to.
- In the same check at 1440 by 900: the column spans x 400 to 1040, and the track x 416 to 1024, width 608, on both halves and both viewers.
- `npx vitest run` over the whole frontend: `Test Files 91 passed (91)`, `Tests 871 passed (871)`; `npm run lint` and `npm run build` clean.

Close calls:

- [x] A half focused from the keyboard shows the browser's own focus ring, a dark outline following its rounded shape, as `/tmp/claude-1000/s/065010784403/scratchpad/070-T1/about-focus-guest-1440x900.png` shows; drawing 53 draws no focused half, and no other link of the app draws a ring of its own. Read `AboutPrivacyPage` in `frontend/src/pages/AboutPrivacyPage.tsx`. Settled: the engineer accepts the ring as it is.
- [x] The header in every screenshot shows "Log in" where drawing 53 shows the account's circle, since every check runs signed out of Clerk; the switch and the page beneath it are what this task draws. Settled: the drawing shows a logged-in user's header, which this task does not touch.

### T2 — The menu's one block

**Status**

- [x]

**Goal**

The menu's foot holds one block, "About & Privacy", that opens on About and is drawn as the open page's on both halves.

**Dependencies**

- T1: the routes `/about` and `/privacy` under `AboutPrivacyPage`, whose switch is the menu's only way on to Privacy.

**Files**

- `frontend/src/components/shell/AboutPrivacyIcon.ts` (new)
- `frontend/src/components/shell/navItems.ts`
- `frontend/src/components/shell/SideDrawer.tsx`
- `frontend/src/components/shell/SideDrawer.test.tsx`
- `docs/vocabulary.md`

**Details**

- "About" and "Privacy" must share one block at the foot of the menu, reading "About & Privacy". It must open one page that shows About or Privacy, switched at its top. (decided)
- The block must open on About, every time. (decided)
- The block must link to `/about` and be drawn as the open page's at either address. (decided)
- The block's link must add an entry to the browser's history, as the menu's other links do, but at an address of `alsoAt` it must replace the current one, as the switch does. (decided)
- The block must carry one mark, a shield holding an "i" with a foot. (decided)
- The mark must be an icon of our own, `AboutPrivacyIcon`, made with `createLucideIcon` from `lucide-react` out of the shapes drawing 52 shows. (decided)
- `frontend/src/components/shell/AboutPrivacyIcon.ts` holds `const AboutPrivacyIcon: LucideIcon` as its default export. Its shapes, in the library's 24 by 24 box, are four paths: `M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z`, `M12 7.5h.01`, `M10.75 11H12v5` and `M10.5 16h3`.
- `NavItem` gains one optional part, and `FOOT_NAV_ITEMS` holds two items:

```ts
export type NavItem = {
  label: string;
  to: string;
  icon: LucideIcon;
  end?: boolean;
  /** The other addresses at which the item is the open page's. */
  alsoAt?: readonly string[];
};

export const FOOT_NAV_ITEMS: NavItem[] = [
  { label: 'About & Privacy', to: '/about', icon: AboutPrivacyIcon, alsoAt: ['/privacy'] },
  { label: 'Settings', to: '/settings', icon: Settings },
];
```

- At each address of `alsoAt` the block must also carry `aria-current="page"`. `NavLink` sets it only at the address it links to, so every item of the menu becomes a `Link` that works out whether its item is open: when React Router's `useMatch({ path: to, end: end ?? false })` matches, which is how `NavLink` judges today, or when the address's path equals one of `alsoAt`. Each item needs a component of its own for the hook.
- Drawing 52 shows the block and its mark. Drawing 63 shows the menu, then the page the block opens.
- `docs/vocabulary.md` must gain this row, above the row "The page that says what Flashy is":

```md
| App | The way to the pages that say what Flashy is and what it keeps about a person | a shield holding an "i", before "About & Privacy" | Side menu, at its foot | `FOOT_NAV_ITEMS`; `AboutPrivacyIcon` |
```

- In `docs/vocabulary.md`, the row "The place for settings" must read, under Where, `Side menu, at its foot, below "About & Privacy"; Settings`.

**Out of scope**

- The half a person read last remembered: never; the block opens About every time.
- A redirect from `/privacy`, or one address with the half as a parameter: never; both addresses stay.

**Done when**

- `npx vitest run src/components/shell/SideDrawer.test.tsx` in `frontend/` passes, with these cases among them: `renders Home, Your library, All practices, then About & Privacy and Settings at its foot, in order when open`; `leads About & Privacy to /about`; and `marks About & Privacy as the open page at /about and at /privacy, and no other block`.
- `grep -nE "label: '(About|Privacy)'" frontend/src/components/shell/navItems.ts` prints nothing.
- In headless Chromium at 390 by 844, a screenshot of Your library with the menu open matches drawing 52 and the first screen of drawing 63, and a press on the block shows the second screen of drawing 63.
- In headless Chromium, as a user and as a guest, the cycle's Judgement holds: the block opens About from Your library; after switches by press and by Enter, one press of back shows Your library; and on Privacy the menu draws the block as the open page's and a press on it shows About, from which one press of back shows Your library.

**Debrief**

- `npx vitest run src/components/shell/SideDrawer.test.tsx` in `frontend/`: `Test Files 1 passed (1)`, `Tests 13 passed (13)`, the three named cases among them. With `|| atAlso` taken out of `NavBlock`, so the block is judged open only as `NavLink` judged it, `marks About & Privacy as the open page at /about and at /privacy, and no other block` failed.
- `grep -nE "label: '(About|Privacy)'" frontend/src/components/shell/navItems.ts` printed nothing, exit 1.
- In headless Chromium at 390 by 844, signed out of Clerk, as a guest and as a user: `/tmp/claude-1000/s/065010784403/scratchpad/070-T2/library-menu-user-390x844.png` matches drawing 52 and the first screen of drawing 63 but for the header's "Log in" where the drawings have the account's circle, and the decks behind the dimming, which are the dev database's; the block measured x 12, y 724, 264 by 48, its mark 20 by 20 at x 29, y 738, as drawing 52's block and mark measure, and the mark's four paths are the four Details gives. A press on the block showed `/tmp/claude-1000/s/065010784403/scratchpad/070-T2/about-from-menu-user-390x844.png`, which matches the second screen of drawing 63 but for the same header. The guest's screenshots beside them differ only by the example banner and the place it pushes everything to.
- In the same check, at 390 by 844 and at 1440 by 900, as a guest and as a user, 4 passes of 4: from `/library`, "Open menu" listed `Home, Your library [current], All practices, About & Privacy, Settings`; the block showed `/about`, "About Flashy", `history.length` 3; presses on Privacy and About, then Tab and Enter, Shift+Tab and Enter, Tab and Enter, each showed the half pressed with focus on it, `history.length` still 3; on Privacy the menu listed `About & Privacy [current]` and no other block current; the block showed `/about` with `history.length` 3; one `goBack()` showed `/library`, "Your library". On a fresh `/privacy`, Enter on the focused block showed `/about` with the menu closed and the history no longer. The check is `/tmp/claude-1000/s/065010784403/scratchpad/070-T2/check.js`, its output `result-guest.txt` and `result-user.txt` beside it. The view was switched to a user's for it and back to a guest's after.
- Tests: `leads About to /about` now asserts `leads About & Privacy to /about`, and `renders Home, Your library, All practices, then About, Privacy and Settings at its foot, in order when open` the menu's new list, each as the Done when names. `leads Privacy to /privacy` is removed, the menu having no Privacy block. Added `opens About & Privacy in place of Privacy, and over any other page, so one back leaves it`, since the replace at an address of `alsoAt` is a decided promise no other test holds; with the link's `replace` taken out it failed.
- `npx vitest run` over the whole frontend: `Test Files 91 passed (91)`, `Tests 872 passed (872)`; `npm run lint` clean; `npm run build` exit 0, with the chunk-size warning it printed before this task.

Close calls:

- [x] The header in every screenshot shows "Log in" where drawings 52 and 63 show the account's circle, since every check runs signed out of Clerk; the menu and the page beneath are what this task draws. Settled: the drawings show a logged-in user's header, which this task does not touch.
