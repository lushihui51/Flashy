# ADR 149: Kept proofs for ending an assistant's approval

## Status

Active

## Context

PDR 095 lets a user disconnect an AI assistant at any time. PDR 097 connects an assistant from the user's approval on, and nothing stops a user from approving again an assistant they disconnected.

An assistant's row alone decides whether it is connected, disconnecting deletes the row, and only a new approval makes one (ADR 148). An approval Clerk has not ended goes on giving good proofs, so a good proof does not say by itself whether its approval is new.

Clerk issues the proofs, in a format it can end an approval from, and Flashy asks Clerk about the calling proof on every call (ADR 146). Clerk's answer names the proof's user and its client id, and nothing else in it stays the same when the proof is refreshed, about once a day. Clerk sends nothing when an approval is given, and has no way to list a user's approvals or to end one by its user and client.

On a Clerk development instance, Clerk ended an approval when handed any proof it had ever issued under it, one three refreshes old included, and then refused that approval's refresh token. It answered a token it did not know with 404. A refresh ended the previous proof at once. Two approvals of one client by one user lived apart, and ending one left the other. After an ending, the approval window showed again for the same client. It ended one when handed a proof ten hours past its expiry, and accepted a second proof of an approval already ended. Clerk's documentation states none of this.

Several accounts of one assistant, and an assistant removed and added again, can share one client id.

Two calls of one assistant can arrive together.

## Decision

We will keep every proof the assistants' server accepts as a row of a table of its own, `assistant_token`, holding its user, its client id, the token and its assistant. The function that checks the assistant's row on every call keeps the proof, before any tool runs, and a test holds it to that.

We will end an assistant's approvals when its user disconnects it, by handing each of its kept proofs back to Clerk and deleting each one Clerk confirms ended. A proof Clerk has not confirmed ended stays, with no assistant.

We will take a proof as a new approval only when none is kept for its user and client id. When the proofs kept for them have no assistant, a call hands those back first, and is refused until Clerk has confirmed every one ended. Flashy then asks Clerk about the calling proof again, and takes it as a new approval if it is still good.

## Alternatives considered

### A disconnected user and client id refused for good

Rejected because the assistant could come back only under a new client id, which not every way of registering gives.

### The latest proof alone kept for each user and client id

Rejected because a second account's approval under a shared client id would never be ended, and would connect itself again.

### The client's registration deleted at Clerk

Rejected because it ends the approval of every user of that client.

### The proofs in a column of `assistant`

Rejected because two calls arriving together could lose one, and a row would have to outlive its disconnecting.

### A table of user and client id pairs beside the proofs

Rejected because the kept proofs already hold both.

## Consequences

**Positive**

- The user who disconnects an assistant and approves it again is connected again, from the same entry in the assistant.
- The user's disconnected assistant never connects itself again without a new approval.
- The developer keeps every proof of two calls that arrive together.

**Negative**

- The owner's database holds tokens that open users' libraries for as long as each is good.
- The database gains one row for each approval on each day it is used.
- The user who approves a disconnected assistant again is refused until Clerk has confirmed the old approvals ended.
- The developer relies on behaviour Clerk does not document, and a change in it shows only when someone tries it against Clerk.
- The developer who answers a call without keeping its proof leaves an approval Flashy cannot end.

**Neutral**

- The user's approval that has never made a call counts as new whenever its first call comes.
