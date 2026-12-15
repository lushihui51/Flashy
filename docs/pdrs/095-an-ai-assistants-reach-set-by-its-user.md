# PDR 095: An AI assistant's reach set by its user

## Status

Active

## Context

A user fills their library by hand. PDR 034 has a deck made on its form and each card added on a card's own form, one card at a time, and until now Flashy's own screens were the only way into a library.

Flashy's owner wants an AI to help a user build decks, and holds that how far an assistant goes should be the user's to adjust.

A person asks an AI assistant such as Claude or ChatGPT for things in plain words, in a conversation outside Flashy. Such an assistant can act in another service once its user connects it to that service, and a person may use more than one assistant.

What an assistant reads goes to the company that runs it. PDR 069 lets a deck reach no one its owner has not chosen, and PDR 062 has Flashy tell a person who else holds what it keeps about them and claim nothing beyond what it does.

A library holds more than the decks its user made. PDR 069 puts in it the decks other people shared with the user, lets the user change and delete their cards and fields for every person who has them, and leaves deleting the deck itself to its owner.

Flashy has no undo, and a deleted card is gone with the user's mastery of it. PDR 075 has Flashy ask on its screens before an act that loses something for good. An assistant acts where Flashy shows nothing.

What can be done to a deck or a card is one of four things: reading it, making it, changing it or deleting it. Reading loses nothing in Flashy, making adds what can be deleted again, changing writes over what the user had, and deleting takes it for good. An assistant that makes a card in a deck first reads the deck's fields, and one that changes or deletes a card first reads it.

Building a deck takes reading and making. A user sees what a step allows in practice only once an assistant has acted, and a person who never opens a setting lives with where it starts.

A user's trust in an assistant changes as they see what it does, and a user may stop using an assistant.

PDR 094 puts everything a person sets up in Flashy on one Settings page.

## Decision

We will let a user connect an AI assistant outside Flashy to their library. An assistant reaches a library only while its user has it connected, and does nothing there that its user could not do themselves.

We will have the user set how far each connected assistant may go, on four steps that each include the one before: the assistant reads the decks and cards in the user's library; it also makes new ones; it also changes the ones the library holds; it also deletes them.

We will start every newly connected assistant on the second step, where it reads and makes. The user moves an assistant's step up or down at any time, and nothing else moves it.

We will show the user every assistant connected to their library, each with its step, and let them disconnect any of them at any time.

## Alternatives considered

### No assistant

Rejected because the owner wants the help, and a user would go on filling every deck by hand.

### Four separate switches, one for each thing an assistant can do

Rejected because some of their sixteen mixes mean little, such as making cards in a deck the assistant cannot read.

### A choice of which decks an assistant reaches, and nothing more

Rejected because it answers where an assistant may go and not how far.

### Reading and making, with nothing to adjust

Rejected because the owner wants the user to adjust how far an assistant goes.

### A new assistant starting on the first step

Rejected because the first thing the user asks for fails, and they must find the setting before the assistant is of use.

### The user choosing the step while connecting

Rejected because it asks about four steps before the user has seen what any of them means in practice.

### A new assistant starting on the last step

Rejected because a person who never opens the setting would have given an assistant the power to delete their cards without choosing to.

## Consequences

**Positive**

- The user asks an assistant outside Flashy for a deck and finds it in Your library.
- The user has an assistant build a deck from their first request, with nothing to set first.
- The user keeps everything they have from being changed or deleted by an assistant until they raise its step themselves.
- The user sees every assistant that reaches their library, and ends any one's reach whenever they choose.

**Negative**

- The user who connects an assistant lets what it reads go to the company that runs it.
- The user who shares a deck cannot keep the assistant of a person they shared it with from reading it.
- The user who raises an assistant to the last step is asked nothing by Flashy before it deletes, and what it deletes is gone with their mastery of it.
- The user who wants an assistant in some of their decks and not others cannot say so.
- The user who wants an assistant to change what they have raises its step first.

**Neutral**

- The user who gives an assistant a higher step gives it every step below.
- The user sets each assistant's step apart from every other's.
