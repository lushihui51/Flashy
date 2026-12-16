# ADR 147: `decks` as an assistant approval's only scope

## Status

Active

## Context

PDR 097 has Flashy tell the user in the approval window, before they approve and in the language they read Flashy in, that the assistant reaches their decks and cards, how far a new one goes and where they change that.

PDR 062 has the Privacy page claim nothing beyond what Flashy does. That page is to say that an assistant the user connects reaches their decks and cards.

Clerk issues an assistant's proof from its own approval window, and Flashy asks Clerk about the proof on every call (ADR 146). The answer names the proof's user and lists its scopes, and the assistants' server (ADR 143) needs nothing else of Clerk.

The window lists each scope asked for by the one description its Clerk instance holds for it, in one language. The user can untick a scope, and the proof then lacks it.

Each Clerk instance holds a list of the scopes a client may ask for and a list of those it is given when it names none, both kept in Clerk and in no file. A client that asks for a scope outside the first list is refused before any window shows. As Clerk ships them, the lists hold `email` and `profile`, which let a client read the user's email address and name, and nothing of decks and cards.

Clerk also gives a client the means to stay approved without asking the user again, even where neither list holds it, which the window lists as "Securely remember your login for later".

An MCP server says which scopes to ask for in its refusals and in the document it publishes, and Claude asks for those.

Clerk lets an app host the approval page at an address of its own, around a component of Clerk's that lists each scope by the same one description.

PDR 091 writes the words of Flashy's screens in each language Flashy has, and the vocabulary gives them in one language, English.

## Decision

We will make `decks` the one scope that opens Flashy to an assistant. The assistants' server names it as the scope to ask for, and a proof without it goes no further.

We will tell the user what the approval opens by that scope's description in each Clerk instance, and leave the window otherwise as Clerk hosts it.

We will let an approval give an assistant nothing of the user but `decks`. In each Clerk instance it is the only scope a client may ask for and the only one given by default. Clerk also lets the assistant stay approved, which opens nothing more.

## Alternatives considered

### Any proof issued for the server's address

Rejected because a client that names other scopes, and a user who unticks the line, would open a library through a window that never showed the line, or showed it declined.

### `email` and `profile` given by default

Rejected because every approval would hand the assistant's maker the user's email address and name, which the Privacy page does not say.

### `openid`, `email` and `profile` allowed when asked for

Rejected because an assistant that asks would be handed them at a tick the user leaves, which the Privacy page does not say.

### The approval page hosted by Flashy, with the line in the user's language

Rejected because the window would become a page of Flashy's, against PDR 097, Clerk's component would still list the scope in English beneath the line, and Flashy has one language to show.

## Consequences

**Positive**

- The user's library opens to no assistant unless the window showed them what the approval opens and they left that line ticked.
- The user's email address and name reach no assistant's maker through an approval.
- The developer builds nothing for the approval window.

**Negative**

- The user who reads Flashy in another language reads in English what the approval opens.
- The user who unticks the line connects nothing, and the assistant asks them again.
- The user of an assistant that asks Clerk for any other scope cannot connect it, and Flashy never learns that they tried.
- The developer keeps the key the same in each Clerk instance and in the server, or every assistant is refused at its first call.
- The developer who widens either list in Clerk makes the Privacy page untrue, with nothing failing.

**Neutral**

- The user also reads "Securely remember your login for later" in the window, in Clerk's words.
