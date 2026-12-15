# ADR 143: One hand-written MCP server for AI assistants

## Status

Active

## Context

PDR 095 lets a user connect an AI assistant outside Flashy to their library, where it reads, makes, changes or deletes decks and cards as far as its user allows, and does nothing its user could not do themselves.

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

We will write the server's tools by hand, each reaching the library through the services and `db_*` functions the routes use, and make no tool from a route. A rule a tool must keep lives in a service, never in a router alone.

## Alternatives considered

### Tools made from the existing routes

Rejected because a route changed for a page would change what every assistant sees.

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
- The developer moves a rule that sits only in a router into a service when a tool needs it.
- The developer adds `ASSISTANTS_URL` to the Railway service's variables before the deploy that reads it, or the app fails to start.
- The user must connect every assistant again if the owner moves the server to another address.

**Neutral**

- The developer finds the assistants' server in the API's process but outside its routers.
