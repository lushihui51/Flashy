# ADR 143: One hand-written MCP server for AI assistants

## Status

Active

## Context

PDR 095 lets a user connect an AI assistant outside Flashy to their library, where it reads, makes, changes or deletes decks and cards as far as its user allows, and does nothing its user could not do themselves.

PDR 096 counts whatever a connected assistant does in a library as done by its user, everywhere in Flashy.

PDR 097 has the user start in the assistant, by giving it Flashy's address.

Claude and ChatGPT each reach an outside service as a remote server of the Model Context Protocol (MCP), over HTTPS. Such a server offers tools, and an assistant chooses among them by what the server says of each.

An assistant keeps the address its user gave it. Claude requires the address in the document the protocol has a server publish to equal the one its user entered.

The protocol's Python library builds such a server as an app that runs inside a FastAPI app. The API is a FastAPI app (ADR 002), and runs with the frontend's files as one service on Railway (ADR 137).

The routes serve Flashy's pages, some composed on the server for one page (ADR 125), and a route changes when its page does.

Routers sit above services, and services above the `db_*` functions that hold every statement, and a handler that is one query calls its `db_*` function directly (ADR 034). Some rules sit in a router and in no service, as `_reject_unknown_keys` in `app/routers/api/card.py` does.

`permitted_origins` in `Settings` lists the browser origins the API accepts. In development it names the frontend's own server, which forwards `/api` alone.

## Decision

We will give AI assistants one MCP server, and run it in the API's process.

We will hold that server's address in a setting of its own, `assistants_url`, and take the address from there wherever Flashy shows, publishes or checks it.

We will write the server's tools by hand, and make no tool from a route.

We will have an act leave exactly the same effects in a library whether a person does it in the web app or an assistant does it through a tool. By default the route and the tool call the same function, and everything the act does happens there. Where a part of the act has to stay in the route, the tool does that part too, and the two are changed together. A test does each act both ways and fails when the effects differ.

## Alternatives considered

### Tools made from the existing routes

Rejected because one route can make, change and delete in a single request, so no one step fits it, and a route changed for a page would change what every assistant sees.

### Nothing of an act ever in a route

Rejected because a part that has to stay in the route would then have no place in the tool.

### A second service, in JavaScript

Rejected because it would be a second thing to deploy, and every tool would reach the data through the API or through database code of its own.

### The address derived from `permitted_origins`

Rejected because it would follow whichever origin stands first in a list, with nothing saying so.

## Consequences

**Positive**

- The developer finds what an assistant can do in one module, apart from what a page can do.
- The developer changes a route for a page, and no assistant sees a difference.
- The user's assistant meets the same rules the user meets on Flashy's screens.

**Negative**

- The developer writes a tool by hand for each thing an assistant is to do, since a new route gives assistants nothing.
- The developer moves what an act does in its route into a service before a tool does that act.
- The developer who leaves a part of an act in its route changes it in two places, the route and the tool.
- The developer adds `ASSISTANTS_URL` to the Railway service's variables before the deploy that reads it, or the app fails to start.
- The user must connect every assistant again if the owner moves the server to another address.

**Neutral**

- The developer finds the assistants' server in the API's process but outside its routers.
