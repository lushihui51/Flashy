# ADR 150: An assistant known by its Clerk client's name

## Status

Active

## Context

PDR 097 counts an assistant once: approving one that is already connected adds no second one and changes nothing about the one there, its step included. It sets one step for two accounts of one assistant, and rejected an entry for every approval.

PDR 095 starts every newly connected assistant on the step where it reads and makes.

Each connected assistant is a row of `assistant` that decides its reach (ADR 148), and a new approval is told from an old one by the proofs kept for its user and client id (ADR 149).

A proof names its client by an id alone, and Clerk's record of the client gives its name. A client that registers itself gets an id of its own for each connection, so two accounts of one assistant arrive as two ids with one name. A client that registers by a file its maker hosts has one id for everyone.

A client declares its own name, and nobody checks it. On a Clerk development instance two clients registered the same name, a client that gave none was recorded under its client id, and a name of 200 characters was accepted.

Clerk's approval window warns that a self-registered client's name is not verified, and names the site the approval returns to.

The naming convention derives a unique constraint's name from its first column (ADR 054).

## Decision

We will know an assistant by its user and the name Clerk records for its client, and hold at most one `assistant` row for each such pair with a unique constraint on `assistant (user_id, name)`.

We will read that name from Clerk at each new approval. Where the user already has a row with it, the approval joins that row and changes nothing about it. Otherwise it makes a row, on the step that reads and makes.

## Alternatives considered

### The name together with the sites its approvals return to

Rejected because a maker that moves that address would give each of its users a second entry, and the approval window already names the site to the user.

### The client id

Rejected because each connection would be an entry of its own, which PDR 097 rejected.

## Consequences

**Positive**

- The user finds two accounts of one assistant, and an assistant removed and added again, as one entry with the step they set.
- The developer gets a second row for one assistant refused by the database, whatever path writes it.

**Negative**

- The user who approves a client that borrows a connected assistant's name gives it that assistant's step, and sees no new entry in Flashy.
- The user whose assistant changes the name it declares can find it as a second entry once they approve it again, on the step every new assistant starts on.
- The user who removes an assistant that gave no name and adds it again can find it as a second entry, since a new client id then stands in for its name.

**Neutral**

- The user reads whatever name a client declared, at whatever length.
