# PDR 070: An invitation by email address, answered in Flashy

## Status

Active

## Context

PDR 069 lets a user share a deck with other people, has the deck's owner alone choose who has it, and lets every person it is shared with delete its cards and its fields.

The owner of a deck knows the people they would share it with, and how to reach them.

Every user logs in with an email address, through Google. Flashy has no usernames.

A person the owner would share with may not use Flashy yet.

A link can be passed on by whoever holds it, to people its sender did not choose.

An app that says whether an address belongs to one of its users tells that to anyone who asks.

PDR 072 gives Flashy one place where a user finds what other people have done that concerns them.

PDR 069 lets a person leave a deck that is shared with them, so joining a deck can be undone.

PDR 099 puts what a user can do to the thing a page shows in that page's header, so what is done to a deck is done from the deck's own page.

## Decision

We will have a deck's owner share it by inviting a person, by the email address that person logs in with.

The person finds the invitation in Flashy, saying who invites them and to which deck, and accepts or declines it. The deck reaches them only when they accept.

An invitation to an address no one has logged in with yet waits, and the person finds it when they first log in with that address.

We will never tell the owner whether an address belongs to a user.

The owner can take an invitation back until it is answered.

We will have the owner run a deck's sharing from the deck's own page: invite a person, see who has the deck and who has not yet answered, and take a person off.

## Alternatives considered

### A link the owner sends

Rejected because a link passed on gives the deck to people the owner did not choose.

### Both a link and an invitation

Rejected because the link's loss stays.

### A username

Rejected because every user would have to choose one before anyone could invite them, and a person with no account could not be invited.

### Either an address or a username

Rejected because every user would still choose a username.

### A look at the deck before answering an invitation

Rejected because joining is undone by leaving.

## Consequences

**Positive**

- The user who owns a deck knows that only the people they name can have it, each by accepting.
- The user invites anyone whose address they know, whether or not that person uses Flashy yet.
- The user's address cannot be tested against Flashy by someone who invites it.

**Negative**

- The user who mistypes an address is not told that it belongs to no one, and whoever logs in with it finds the invitation.
- The user invited to a deck accepts it before they can look at it.

**Neutral**

- The user invited before they have used Flashy has their address kept by it until they answer or the owner takes the invitation back.
