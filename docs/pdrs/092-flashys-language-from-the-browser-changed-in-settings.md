# PDR 092: Flashy's language from the browser, changed in Settings

## Status

Active

## Context

PDR 091 writes every word a screen shows in each language Flashy has.

A browser tells a site which languages its user asks for. A person on a shared or borrowed computer reads a browser that was set for someone else.

A person who cannot read English cannot find a setting that is written in English.

A person uses Flashy on a phone and on a wide screen, and their browsers there may ask for different languages.

A guest has no account. PDR 062 has a page say what Flashy keeps about a person, and Flashy keeps nothing about a guest. The one thing Flashy keeps about how a user reads it is their time zone, taken from the browser without asking.

PDR 093 shows every guest an example library, and lands a guest who logs in on Home, in their own account. Flashy's owner holds that an account has no relationship to the guest who looked around before it.

PDR 094 gives Flashy one Settings page for everything a person sets up, reached by anyone from every page.

## Decision

We will show a person Flashy first in the language their browser asks for, when Flashy has that language, and in English otherwise.

We will let anyone, guest or user, change the language, in Settings.

We will keep a user's choice with their account, so it meets them on every device, and a guest's choice on the device they made it on.

A guest's choice reaches no account. An account that holds no choice shows the language the browser asks for, when Flashy has it, and English otherwise.

## Alternatives considered

### The browser's language with nothing to change

Rejected because a person on a shared or borrowed computer is stuck with its language.

### A setting only, starting in English

Rejected because a person who cannot read English has to find the setting in English first.

### The choice kept on the device only, for everyone

Rejected because a person who chose a language chooses it again on each device whose browser is in another.

### The choice never kept

Rejected because a person whose browser is in another language chooses again on every visit.

### An account that holds no choice taking the guest's

Rejected because it ties an account to what a guest did on a device.

### The guest's choice always winning over the account's

Rejected for the same reason.

## Consequences

**Positive**

- The user who does not read English opens Flashy and reads it at once, when Flashy has their language.
- The user who chose a language reads Flashy in it wherever they log in.

**Negative**

- The user who chose a language as a guest, on a browser set to another, chooses it once more in their new account.
- The user who reads no English, on a browser that asks for it, reaches the choice among words they cannot read.

**Neutral**

- The user who is not logged in keeps their choice on the device they made it on, and nowhere else.
