# PDR 097: An assistant connected by approving it

## Status

Active

## Context

PDR 095 lets a user connect an AI assistant outside Flashy to their library, shows them every assistant connected with its step, and has no one but the user move a step.

An assistant takes an outside service in one of two ways: by an approval its user gives in a window the assistant opens, or by a key the user copies from the service and pastes into the assistant. Claude takes an approval or a key, and ChatGPT takes an approval and no key.

With an approval, connecting starts in the assistant, from the service's address. The window where the user logs in and approves is the sign-in service's own, in its look and words, as Flashy's log-in dialog is.

Left as the sign-in service makes it, that window lists the user's email address, staying logged in and their basic profile, and says nothing of decks and cards.

The sign-in service shows one more line in that window, in words Flashy's owner writes. The line is written once, ahead of any approval, and says the same whichever assistant is approved.

PDR 092 shows a person Flashy in the language their browser asks for or the one they chose, and PDR 091 writes the words of Flashy's own screens in each language Flashy has. The approval window is not one of those screens, and a user who reads Flashy in another language may not read a line in English.

A key is a secret, and whoever holds it reaches the library it opens.

A user does not know the address an assistant asks for, and the steps are taken outside Flashy, where Flashy shows nothing.

Nothing outside Flashy stops a user approving an assistant that is already connected. A user can remove Flashy inside an assistant and add it again without disconnecting the assistant in Flashy, and a user may hold two accounts of one assistant.

PDR 095 sets how far an assistant goes on four steps, from reading the user's decks and cards to deleting them, and starts a newly connected assistant where it reads and makes. Reaching decks and cards can therefore mean anything from reading them to deleting them, and an assistant approved again stands on whichever step its user last set.

PDR 094 puts everything a person sets up in Flashy on its Settings page, which a user approving outside Flashy does not see.

## Decision

We will have a user connect an AI assistant by approving it, and in no other way: Flashy gives out no key. The user starts in the assistant and gives it Flashy's address, and the assistant opens a window where they log in to Flashy, if they are not logged in, and approve it. An approved assistant is connected from then on.

We will tell the user in that window, before they approve and in the language they read Flashy in, what the approval opens: that the assistant reaches their decks and cards, how far a newly connected one goes, and where they change that. What it says holds whether the assistant is new or already connected.

We will show the user, in Flashy, how to connect an assistant.

We will count an assistant once. Approving an assistant that is already connected adds no second one and changes nothing about the one there.

## Alternatives considered

### A key that Flashy shows and the user pastes into the assistant

Rejected because a user of an assistant that takes no key could not connect it.

### Both an approval and a key

Rejected because it is a second way to learn for one act, and no assistant named takes a key alone.

### Nothing in the window about what the approval opens

Rejected because the user approves without being told the one thing the approval opens.

### A line saying that the assistant reads decks and cards and makes new ones

Rejected because it is untrue when a user approves again an assistant whose step they moved.

### A line naming everything the last step allows

Rejected because it tells a user at a first approval that the assistant may delete, which it cannot until they raise its step.

### The line in English for every user

Rejected because a user reading Flashy in another language may approve without understanding what the assistant can reach.

### A new entry among the user's assistants for every approval

Rejected because only the day each was connected would tell two entries of one name apart, and one its assistant no longer uses would stay until the user worked out which to disconnect.

### An assistant approved again starting over on the step every new assistant starts on

Rejected because a step the user set would be undone by something done outside Flashy, with nothing saying so.

## Consequences

**Positive**

- The user connects every assistant the same way, and copies nothing secret.
- The user finds in Flashy how to connect an assistant.
- The user reads in the window, before approving, that the assistant reaches their decks and cards, how far a new one goes and where they change that.
- The user who reads Flashy in another language reads in that language what the approval opens.
- The user never meets one assistant twice among their connected assistants, and a step they set stays as they set it however often they approve.

**Negative**

- The user cannot start connecting inside Flashy, and leaves it for the assistant.
- The user approves in a window in the sign-in service's look, where one line alone is in Flashy's words.
- The user who approves again an assistant whose step they moved reads how far a new one goes, not how far theirs does.
- The user whose assistant takes only a key cannot connect it.
- The user with two accounts of one assistant sets one step for both, and disconnects both at once.

**Neutral**

- The user who removes Flashy inside an assistant and adds it again finds the assistant in Flashy as they left it.
