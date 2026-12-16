# PDR 076: An account deleted, leaving others' decks whole

## Status

Active

## Context

A user may stop using Flashy and want everything it holds about them gone.

Flashy holds, for each user, their account, their sign-in through a sign-in service, and everything they made and rated. Deleting an account at the sign-in service leaves everything Flashy holds about it.

Until a user could delete their own account, no way in Flashy deleted one.

PDR 069 lets a user share a deck with other people, keeps a shared deck to the user who made it, and lets every person it is shared with add and change its cards. So a user's decks can sit in other people's libraries, and what a user made, a recording of their own voice among it, can sit in a deck that is someone else's.

A card two people worked on belongs to neither alone, and each person on a shared deck has their own mastery of every card in it.

PDR 072 puts a user's name in the lines that tell other people what the user did to a deck they share.

PDR 075 has Flashy ask before any act that loses something, saying who loses what and that it cannot be undone.

PDR 093 lands a user who logs out on Home, in the example library.

Google's sign-in review expects an app's privacy policy to say how a person gets their data deleted.

A deletion done by hand on request has the user write, wait, and trust that it happened.

PDR 061 let a user delete their account with everything they made, when nothing a user made sat anywhere but in their own library. This record replaces PDR 061 to say what becomes of the decks a user shares and of what they put into other people's decks, and restates the rest unchanged.

## Decision

We will let a user delete their own account, themselves, at any time.

We will delete it only once the user has confirmed it, told that it cannot be undone.

Deleting an account takes the account, its sign-in and everything in the user's own library, at once. A deck the user shared leaves every person it was shared with, as a deleted deck does.

The user leaves every deck shared with them, as if they had left it themselves. What they put into those decks stays, as part of the deck.

We will take the user's name out of every line that tells other people what they did, and keep nothing else of them.

We will leave a user whose account is deleted where logging out leaves them.

## Alternatives considered

### Deletion on request to Flashy's owner, done by hand

Rejected because the user writes, waits, and must trust that it happened.

### Both the user's own deletion and a request to the owner

Rejected because the user's own deletion alone is chosen, and a request would do nothing it does not.

### Taking out everything the user made, from other people's decks too

Rejected because an owner would lose cards from their own deck, with every person's mastery of them, when another user leaves Flashy, and a card two users worked on belongs to neither alone.

### Keeping the user's name in other people's lines

Rejected because the user asked for everything of theirs to go, and their name would still show on other people's screens.

## Consequences

**Positive**

- The user deletes their account and everything in it themselves, whenever they choose, with nothing to wait for.
- The user who deletes their account leaves nothing of theirs in Flashy but what they put into other people's decks, and their name on none of it.
- The user who owns a deck keeps it whole when a person it was shared with deletes their account.

**Negative**

- The user who confirms a deletion by mistake loses everything they made, their mastery included, with no way back.
- The user who deletes their account leaves in other people's decks what they added, a recording of their own voice included, unless they delete it before they go.
- The user loses a deck shared with them, with their mastery of it, when its owner deletes their account.

**Neutral**

- The user whose account is deleted finds themselves where logging out leaves them, in the example library.
- The user who comes back after deleting their account starts with an empty one.
- The user reads a line about a person whose account is gone with no name on it.
