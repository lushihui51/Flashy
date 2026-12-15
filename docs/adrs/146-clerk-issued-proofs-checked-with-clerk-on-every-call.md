# ADR 146: Clerk-issued proofs checked with Clerk on every call

## Status

Active

## Context

PDR 095 lets an AI assistant reach a library only while its user has it connected. PDR 097 has the user connect it by approving it in a window that is the sign-in service's own, and gives out no key.

Assistants reach Flashy through one MCP server, at the address in `assistants_url` (ADR 143). Every call an approved assistant makes carries a proof of the approval, an OAuth access token. MCP lets a separate service issue a server's proofs, and requires the server to refuse a proof that was not issued for it.

Clerk is the authentication provider, and the API checks the session tokens it issues against Clerk's public keys (ADR 007). No program but Flashy's frontend can hold a session token.

Clerk can run an approval on its own sign-in and consent pages. The approval yields an access token that lasts a day and a refresh token that lasts ten years.

Clerk issues access tokens in one of two formats, by one switch for the whole instance, kept in Clerk and in no file. A token in the default format can be checked without asking Clerk. A token in the opaque format is a random string, and only Clerk says whose it is and whether it is still good.

Clerk ends an approval only when handed an access token it issued under that approval, and refuses to do so from one in the default format.

Another switch of the instance has Clerk record in a proof the server address its client named. Anyone can register a client with Clerk, with no credentials, where the instance allows it.

The backend holds its Clerk instance's secret key and calls Clerk's server API with it (ADR 141). The app carries no rate limiter (ADR 140).

## Decision

We will have Clerk issue every assistant's proof, from the Clerk instance that signs users in, and issue none ourselves.

We will set each Clerk instance to issue proofs in the opaque format, and ask Clerk about the proof on every call an assistant makes. We will refuse a proof that Clerk does not confirm, and a proof in any other format.

We will set each Clerk instance to record the address a proof was issued for, and refuse a proof that was not issued for `assistants_url`.

A test calls the assistants' server with no proof and with each kind of proof we refuse, and fails if any of those calls reaches a tool.

## Alternatives considered

### An approval service of Flashy's own, inside the API

Rejected because we would write and keep safe the endpoints that register, approve, exchange and refresh, and the approval page would be Flashy's own, against PDR 097.

### A second approval vendor in front of Clerk

Rejected because two identity services would be kept in step by hand.

### The default format, checked inside Flashy

Rejected because Clerk ends no approval from a token in that format.

### Asking once for each proof, and trusting the answer until the proof expires

Rejected because an approval ended anywhere but in Flashy would keep working there for up to a day.

### No tie between a proof and the server's address

Rejected because a proof approved for any purpose at this Clerk instance would open a library.

## Consequences

**Positive**

- The developer writes and keeps safe no code that issues a token.
- The user's approval stops opening their library at the assistant's next call, wherever it was ended.
- The user's library opens to no proof they approved for another service.

**Negative**

- The user's assistant waits on one request to Clerk at every call, and can do nothing in Flashy while Clerk is down.
- The user finds an assistant they approved in Flashy only once it has made its first call, since Clerk tells Flashy of no approval.
- The developer keeps two switches in each Clerk instance and in no file, where a change to them is seen by no review, and an instance left on the default format refuses every assistant.
- The owner accepts that a flood of false proofs in the right format reaches Clerk, one request each.

**Neutral**

- The developer finds the backend checking two kinds of Clerk token in two ways: a session by Clerk's public keys, and a proof by asking Clerk.
