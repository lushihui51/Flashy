# PDR 098: A dimmed screen telling guests to log in

## Status

Active

## Context

PDR 093 shows a visitor who is not logged in an example library to look through, and lets them change nothing. This record calls such a visitor a guest.

PDR 093 tells a guest on every page that what they see is an example and that logging in opens all of Flashy, and keeps the way to log in on every page. The words stand in a banner across the top of every page, and "Log in" sits in the top bar, directly beneath the banner, in yellow.

Most guests come to look.

What only a user can do sits on many surfaces: the buttons that start, start again or end a run, the press that rates a card, and every form. Most of it begins by opening something a user fills in.

Not all of it would change the example library, and not all of it is a form. PDR 095 lets a user connect an AI assistant to their library, and PDR 097 has Flashy tell how one is connected, on something that is not a form. A guest who followed it would connect an assistant to an account of their own while Flashy still showed them the example.

Not everything a guest sets is a user's alone. PDR 094 lets a guest reach the Settings page, and PDR 092 lets them change Flashy's language there.

PDR 051 puts Done alone at the foot of a form that only shows what cannot be changed. A deck's board already reads that way while its practice has an active run, greyed, with Done alone.

PDR 055 has the user show a card's answers in one action and rate each answer on its own, then move on to the next card. Choosing a rating takes two presses with nothing typed and changes nothing; the card is rated only when the user moves on. A rated answer is seen only once a rating is chosen.

While a picker's list is open, the page behind it is dimmed, and a tap on the dimmed page closes the list and acts on nothing.

PDR 031 meets every failure where it happened and lets nothing pop up over the page. A message that pops up sits away from what was pressed and is gone in seconds.

"Log in" opens a dialog that asks for an email.

A sentence shown at a control sits beside what was pressed, in a different place on every surface. A sentence shown in one place is found there every time, away from the control that was pressed.

Whatever the dimming covers fades with the page, the words on it included. The banner's words are white on ink, and small white words set straight on a dimmed page stand at about 3.5 to 1 against it, less than small text needs.

PDR 058 greyed every form for a guest, dimmed the screen at every press that would change the example library, and said in particulars which press on a run's card dims it. This record replaces PDR 058 to say what the greying and the dimming are for, so that they reach what is not a form and what would change nothing in the example library, and restates the rest without its particulars.

## Decision

We will let a guest see how everything in Flashy is done, and do none of what only a user can. A guest opens and reads whatever only shows something.

By default, whatever a user fills in or acts on to do such a thing opens for a guest greyed and unchangeable, so they see what it asks and put in nothing that would be lost. A guest may be let a step further where it shows them more and loses them nothing.

We will give one answer to every press of a guest on what only a user can do, a press on anything greyed for them included: the whole screen dims but for the words that already tell them to log in and the way to do it. No new sentence appears with the press. A tap anywhere else brings the screen back as it was, and nothing has changed.

## Alternatives considered

### A sentence at each control

Rejected because it would show in a different place on every surface, and every new control would need a place of its own.

### "Log in" as the only thing that can be pressed once the screen has dimmed

Rejected because a guest who pressed out of curiosity would be shut out of the example until they logged in or loaded the page again.

### The controls greyed, with nothing dimming

Rejected because a press would answer with nothing, and the app would look switched off.

### The press opening the log-in dialog

Rejected because the guest would be asked for an email with no word of why.

### A message that pops up

Rejected because it would sit away from what was pressed and be gone in seconds.

### The banner dimmed with the rest of the screen

Rejected because the banner's sentence would fade at the moment it says why the press did nothing.

### The banner's sentence again beneath "Log in"

Rejected because the same words would stand twice a finger's width apart, the lower ones hard to read on the dimmed page.

### A different sentence beneath "Log in"

Rejected because it would add a second sentence to read, still in small white words on the dimmed page.

### Nothing a user fills in opening for a guest

Rejected because every way to start or change a thing would answer with the same dimmed screen, and the guest would never see how a thing is done.

### What a user fills in working for a guest until the press that would keep it

Rejected because the guest would learn after typing that none of it is kept.

### Only the form of a thing that exists opening

Rejected because the same kind of press would then do two different things.

### Greying for forms alone, and dimming only where the example library would change

Rejected because a guest who followed what tells how an assistant is connected would connect one to an account of their own while Flashy still showed them the example.

### Each surface's particulars named in this record

Rejected because each new surface a guest meets would then replace the record, while what the greying and the dimming are for stays the same.

## Consequences

**Positive**

- The user who is not logged in sees the screen answer every such press, and reads why once, at full strength.
- The user who is not logged in sees what each thing asks of them, and puts in nothing that could be lost.
- The user who is not logged in makes, changes and connects nothing of their own while they look at the example.

**Negative**

- The user who is not logged in taps once more to get back to the page.
- The user who is not logged in reads the reason at the top of the screen, away from the control they pressed.
- The user who is not logged in cannot try out what is greyed for them.
- The user who is not logged in meets some things greyed whose use would change nothing in the example.

**Neutral**

- The user who is not logged in meets an empty, greyed form wherever they start a new thing.
- The user who is not logged in finds no sentence of its own on what is greyed.
- The user who is not logged in sees no sentence appear with the press, only the screen going dark around the words that tell them to log in and the way to do it.
