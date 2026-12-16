# ADR 144: One service for frontend, API and AI assistants

## Status

Active

## Context

The frontend is a single-page app that Vite bundles into static files (ADR 004), and the API is a FastAPI app (ADR 002).

A page's address is a path the frontend's router resolves in the browser (ADR 089), so no file on a server bears its name.

AI assistants reach one MCP server that runs in the API's process (ADR 143). Its address, and that of the document the protocol has it publish, are outside `/api` and name no file.

In development the frontend's own server serves the pages and forwards `/api` to the API, so the browser sees one origin there.

The code allows a second origin: the API's CORS setting takes a list of origins, and the frontend takes the API's address from a setting that defaults to its own origin.

Every request the frontend makes carries an `Authorization` header (ADR 007) or an `X-Timezone` header (ADR 019), and either makes a browser ask permission before the request when the API is on another origin.

A response the API fails to produce carries no CORS headers, so across origins the browser reports it as no connection, whatever its status. The frontend reads a request that got no response as a lost connection, and a response with a status as a failure of that status (ADR 065).

Some static hosts forward a path to another server, each in its own way.

ADR 128 put the frontend and the API in one service, answered every address outside `/api` that names no file with the frontend's `index.html`, and had the API serve `/api` alone in development. The assistants' server makes the last two untrue, so this record restates ADR 128.

## Decision

We will serve the frontend, the API and the assistants' server from one origin, by one service. That service is the only thing we deploy.

The service's process serves the built frontend's files, and answers an address outside `/api` that is neither a file nor a route of its own with the frontend's `index.html`, so that a page's address opens the app.

Where no built frontend exists, which is how development runs, the process starts and serves its own routes alone, and the frontend's own server serves the pages and forwards `/api`.

## Alternatives considered

### The frontend on a static host and the API on an address of its own

Rejected because every request would be preceded by a permission request, a failed response would read as a lost connection unless every endpoint mapped its failures, and two things would deploy that must agree on the API's shape.

### One origin through a static host that forwards `/api` to the API

Rejected because it is two providers, and the forwarding is a feature of the particular host.

### The assistants' server as a service of its own

Rejected because it would be a second thing to deploy, which must agree with the API on the shape of the data.

## Consequences

**Positive**

- The developer deploys one thing, and the frontend and the assistants' server always ship with the API they were built against.
- The user's browser makes no cross-origin request in production, so a response the API fails to produce reaches the frontend with its status.
- The developer maps no database outage to 503 on every endpoint, since the browser hides no failed response.
- The developer runs development with two servers and nothing built.

**Negative**

- The developer's change to the frontend alone restarts the API and the assistants' server.
- The user is served the frontend's files by the API's process, with no content network in front.
- The developer's deployed build needs both Node and Python.
- The developer who tries an assistant in development points it at the API's own server, since the frontend's forwards `/api` alone.

**Neutral**

- The developer who wants a content network in front adds one with no change to the code.
