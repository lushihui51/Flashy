# PDR 087: A few colors that each mean one thing

## Status

Active

## Context

Flashy is for anyone memorizing anything: adults preparing for a certification, students, people learning a language, hobbyists and trivia players.

Most screens offer several acts, and one of them is what a user on that screen most often came to do, such as starting a run on a practice's own page. On a screen that lists things, such as Your library or All practices, the acts often weigh alike.

A run puts a card and its answers through states the user reads as they go. PDR 055 keeps every answer hidden until one action shows them all, and has the user rate each answer on its own. A rating is Again, Hard, Good or Easy. Hard, Good and Easy pass a card and Again fails it, so a card can pass with a struggle. A card in a run is passed, failed, retrying or not yet seen, and the run raises or lowers its mastery.

A run can leave a card's mastery where it was, and an attempt can leave a field of a card neither shown nor asked.

Things also go wrong outside a run. PDR 031 meets every failure where it happened: a save that fails says so beside its control, a sentence takes the place of content that will not load or of a thing that is gone, and one banner at the top of every page says when the connection is lost.

A color that carries a meaning draws the eye wherever it appears. A user who meets one color in two meanings cannot tell from the color which is meant.

More colors can mark more states, but each one added is another meaning for the user to learn, and a screen of many colors draws the eye to many places at once.

The app is named Flashy.

PDR 093 shows a visitor who is not logged in every page of the app, filled from an example library, and keeps the way to log in on every page for the one who wants an account. Only a visitor who is not logged in sees "Log in". It is yellow on every page they see, in the top bar, where no page's main action sits, and the logo is yellow too.

PDR 086 gives Your library and a deck's page a search, and marks the letters the user typed wherever they are found, in a deck's name and in a card's values. None of the eight colors means that something matched.

A hidden answer shows in a run, and a search's mark shows in Your library and on a deck's page, so the two never share a screen.

PDR 054 gave the app eight colors with one meaning each, and named in its Decision the one thing that is yellow without being a main action. This record replaces PDR 054 to say what one meaning per color is for, and to let a color be used further where the screen makes plain which use is meant.

## Decision

We will give the app a small set of colors, and each color one meaning, the same on every screen, so the user reads what a color means from the color alone:

- Yellow is the main action, the one thing a screen is for. A screen has at most one, and a screen whose acts weigh alike may have none.
- Yellow tint is what is hidden until the user shows it.
- Ink is what is said and what is done: words, outlines and shadows, and anything done.
- Muted grey is what stands aside: what names or places something, and what is neither done nor wrong.
- Line grey is what separates or has not happened.
- Red is something that went wrong or was a struggle. Red means nothing else.
- The ground color is the page, and white is what sits on it.

Any color but red may be used beyond its meaning, only where the screen makes plain which use is meant.

## Alternatives considered

### Bright purple, yellow, mint and peach together

Rejected because many bright colors draw the eye everywhere and mean nothing in particular.

### Purple, with green, coral and orange for outcomes

Rejected because the outcome colors read as a traffic light set against the page.

### Retrying in yellow, orange, blue or a hatched pattern

Rejected because yellow already means the main action, and each of the others adds a color for a single meaning.

### Hard in ink, like the other passing ratings

Rejected because a pass with a struggle is not the same as Good.

### Each color tied to the places it appears

Rejected because every new screen that shows a known state in a new place would need a new decision.

### Exactly one yellow thing on every screen

Rejected because a screen whose acts weigh alike, such as a list, would have one of them marked as the main one for the user.

### No use of a color beyond its meaning

Rejected because each further use would need a color of its own, and each color added is another meaning for the user to learn.

### A further use of a color wherever it suits

Rejected because a user who meets one color in two uses on one screen cannot tell from the color which is meant.

## Consequences

**Positive**

- The user who is logged in finds the main action on any screen that has one by its yellow.
- The user reads red as something that went wrong or was a struggle wherever it appears, in a run, beside a failed save or in the connection banner.
- The user meets a new screen's states in the colors they already know.

**Negative**

- The user who meets a color in a further use tells which is meant from the screen, not from the color.
- The user finds one act on a screen marked as the main one, even where another weighs nearly as much to them, and none marked on a screen whose acts weigh alike.
- The user meets the same red for a failure and for a struggle, and tells them apart by what the red sits on.

**Neutral**

- The user sees a Hard rating in red although it passes the card.
- The user sees a retrying card and a card whose mastery did not change in the same grey as a label.
