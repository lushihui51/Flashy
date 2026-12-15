# PDR 097: An assistant connected by approving it

## Status

Active

## Context

PDR 095 lets a user connect an AI assistant outside Flashy to their library, shows them every assistant connected with its step, and has no one but the user move a step.

An assistant takes an outside service in one of two ways: by an approval its user gives in a window the assistant opens, or by a key the user copies from the service and pastes into the assistant. Claude takes an approval or a key, and ChatGPT takes an approval and no key.

With an approval, connecting starts in the assistant, from the service's address. The window where the user logs in and approves is the sign-in service's own, in its look and words, as Flashy's log-in dialog is.

A key is a secret, and whoever holds it reaches the library it opens.

A user does not know the address an assistant asks for, and the steps are taken outside Flashy, where Flashy shows nothing.

Nothing outside Flashy stops a user approving an assistant that is already connected. A user can remove Flashy inside an assistant and add it again without disconnecting the assistant in Flashy, and a user may hold two accounts of one assistant.

## Decision

We will have a user connect an AI assistant by approving it, and in no other way: Flashy gives out no key. The user starts in the assistant and gives it Flashy's address, and the assistant opens a window where they log in to Flashy, if they are not logged in, and approve it. An approved assistant is connected from then on.

We will tell the user in Flashy how an assistant is connected: Flashy's address, and what to do with it in the assistant.

We will count an assistant once. Approving an assistant that is already connected adds no second one and changes nothing about the one there.

## Alternatives considered

### A key that Flashy shows and the user pastes into the assistant

Rejected because a user of an assistant that takes no key could not connect it.

### Both an approval and a key

Rejected because it is a second way to learn for one act, and no assistant named takes a key alone.

### A new entry among the user's assistants for every approval

Rejected because only the day each was connected would tell two entries of one name apart, and one its assistant no longer uses would stay until the user worked out which to disconnect.

### An assistant approved again starting over on the step every new assistant starts on

Rejected because a step the user set would be undone by something done outside Flashy, with nothing saying so.

## Consequences

**Positive**

- The user connects every assistant the same way, and copies nothing secret.
- The user finds in Flashy the address an assistant asks for, and what to do with it.
- The user never meets one assistant twice among their connected assistants, and a step they set stays as they set it however often they approve.

**Negative**

- The user cannot start connecting inside Flashy, and leaves it for the assistant.
- The user approves in a window in the sign-in service's look and words, not Flashy's.
- The user whose assistant takes only a key cannot connect it.
- The user with two accounts of one assistant sets one step for both, and disconnects both at once.

**Neutral**

- The user who removes Flashy inside an assistant and adds it again finds the assistant in Flashy as they left it.
