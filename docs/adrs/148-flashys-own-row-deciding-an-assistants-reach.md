# ADR 148: Flashy's own row deciding an assistant's reach

## Status

Active

## Context

PDR 095 lets an AI assistant reach a library only while its user has it connected, and lets the user disconnect it at any time.

PDR 095 has the user set how far each assistant may go, on four steps that each include the one before: reading decks and cards, making new ones, changing them and deleting them. The user moves a step at any time, nothing else moves it, and the user is asked for no step while connecting.

Clerk issues an assistant's proof, and Flashy asks Clerk about it on every call (ADR 146). The proof must hold the scope `decks` (ADR 147). Its scopes are fixed when the user approves, and it lasts a day.

Clerk ends an approval only when handed a token it issued under that approval, and can be unreachable when a user disconnects. An approval that has not ended goes on giving good proofs.

Clerk can hold data of an app's own about each user, which a server reads and writes by calling Clerk. ADR 135 keeps product facts about a user out of it.

The assistants' server offers tools written by hand (ADR 143), each of which reads, makes, changes or deletes.

## Decision

We will keep each connected assistant as a row of a table of its own, `assistant`, holding its user, its name and its step, and have that row alone decide whether the assistant is connected and how far it goes. A good proof with no row opens nothing, and only a new approval makes a row.

We will register every tool with the step it needs, and have one function check the calling assistant's row against that step on every call, before the tool does anything. A test fails on a tool registered without a step.

We will disconnect an assistant by deleting its row, whether or not Clerk answers. We also ask Clerk to end the approval, and nothing in Flashy waits for that.

## Alternatives considered

### The step as scopes inside the proof

Rejected because scopes are set when the user approves, which is when PDR 095 asks for no step, and a moved step would reach a proof already issued only after up to a day.

### The step in Clerk's data about the user

Rejected because a product fact would live with the sign-in service.

### Clerk as the authority, with any good proof counting as a connected assistant

Rejected because an approval Clerk did not end would connect itself again, with no approval and no error.

### Disconnecting that fails whenever Clerk does not confirm

Rejected because the user could not disconnect while Clerk is down.

## Consequences

**Positive**

- The user's change of a step, and their disconnecting of an assistant, holds from the assistant's next call.
- The user disconnects an assistant while Clerk is down.
- The developer finds everything that decides an assistant's reach in one table, read by one function.
- The developer who adds a tool and gives it no step gets a failing test.

**Negative**

- The developer who gives a tool too low a step lets an assistant go further than its user set, with nothing failing.
- The developer meets a good proof that Flashy refuses as a normal state, and not as a fault.
- The server reads the assistant's row on every call.

**Neutral**

- The user's assistant is told by Flashy, and not by Clerk, that its step is too low.
