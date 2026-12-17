# Project

- Flashy is a flashcard web app.
- The user is a person using the app, not the engineer or the product owner building it; there are none yet, so a product decision covers only what is built.
- A drawing is a phone screen, 390 by 844, or a wide screen, 1440 by 900, whichever the human names.
- Auth is Clerk: CurrentUserDep in app/dependencies.py verifies a session on every route of a method other than GET, and ViewerDep answers a GET with no Authorization header as the example user, on every route under /api but GET /api/health.
  - Reason: ADR 007, ADR 130, ADR 145
  - Guard: tests/api_tests/test_auth_scoping.py, tests/api_tests/test_route_table.py

# Commands

- Run Python through `uv run` or inside .venv.
- Run frontend tests with `npx vitest run` in frontend/ rather than `npm run test`.
  - Reason: npm run test is watch mode and does not exit
- Dry-run a new migration on a `pg_dump` copy of the dev database, then apply it with `alembic upgrade head` in the task that writes it, keeping the dump until that task is committed.
  - Reason: fastapi dev reloads new models before the schema
- Before reverting an applied migration, take the dev database back past it with `alembic downgrade`; where it has no downgrade, restore the dump, once the human agrees.
  - Reason: alembic fails on a revision whose file is gone
- See a page of the running app, or check a frontend change, in headless Chromium through playwright-core, from the scratchpad: a guest's view at localhost:5173, a user's at localhost:5174.
- Serve the user's view with `DEV_AUTH_USER_ID=<id> PERMITTED_ORIGINS='["http://localhost:5174"]' uv run fastapi dev --port 8001` and `VITE_DEV_AUTH=1 VITE_API_BASE_URL=http://localhost:8001 npm run dev -- --port 5174`, the id from .env.
  - Reason: ADR 145, ADR 132
- Run a browser check signed out of Clerk, at each of a drawing's screen sizes, as a user and as a guest.
  - Reason: ADR 132
- Run the record citation guard with `uv run pytest tests/api_tests/test_record_citation_guard.py -q`.

# Hard rules

- Regenerate frontend/src/api/types.ts with `npm run gen:api` after any change under app/models/ or app/routers/, commit it with that change, and never edit it by hand.
  - Reason: ADR 006
- Commit a frontend change only when `npx vitest run`, `npm run lint` and `npm run build` are all clean over the whole frontend, and a backend change only when `uv run pytest` is clean but for the record citation guard.
  - Reason: ADR 041
- Never push to main; a change reaches main only by a pull request with every CI check green.
  - Reason: ADR 041
- Change a database's schema only through an alembic migration, never from code under app/.
  - Reason: ADR 045
  - Guard: tests/api_tests/test_schema_guard.py
- Keep mastery arithmetic only under app/mastery/, never in SQL, a SQLModel expression or a trigger.
  - Reason: ADR 116
  - Guard: tests/api_tests/test_mastery.py
- Append to review_log only through record_review_group in app/services/mastery.py, and never update or delete its rows outside the deletion closure.
  - Reason: ADR 011
- Delete a deck, field or card only through compute_deletion_impact then apply_deletion in app/services/deletion.py, inside the deleting transaction.
  - Reason: ADR 118
- Take every instant from the server's clock in UTC, never from a caller, and use app_user.timezone only to render a user-facing date at read time, never to store, order or compare an instant.
  - Reason: ADR 019
  - Guard: tests/api_tests/test_user_timezone.py
- Start a full `pytest` only when `pg_stat_activity` shows no other connection to the TEST_DATABASE_URL database.
  - Reason: peer sessions share TEST_DATABASE_URL
- Never delete rows from the dev database as cleanup after a browser check; seeded data stays.
- Never report a touch-only interaction as checked; a browser check drives a mouse, and no device can reach the dev server.
- Write no sentence a user reads in the backend; give every refusal a screen reaches a code, and choose its sentence from docs/vocabulary.md by that code, never by the error's message.
  - Reason: ADR 070
- Keep harshest-wins consistent between submit_rating in app/services/run.py and the strategy's prompt-side target in app/mastery/.
  - Reason: ADR 116
- Write a "" card_field_value row for every existing card in the same transaction as any path that adds a field to a deck.
  - Reason: ADR 057
- Scope every read and write to the requesting user, so another user's resource returns 404.
  - Reason: ADR 034
  - Guard: tests/api_tests/test_auth_scoping.py
- Keep the backend layers, app/routers/api/ over app/services/ over app/database_ops/, dependencies downward only, every statement and session call in a `db_*` function.
  - Reason: ADR 034, ADR 055
  - Guard: tests/api_tests/test_layering_guard.py
- Write last_activity_at only through touch() in app/services/activity.py, on every write that is user activity.
  - Reason: ADR 117
  - Guard: tests/api_tests/test_activity_tracking.py
- Carry a form's return addresses as the ?cancelTo= and ?returnTo= URL parameters, read only through internalReturnTo in frontend/src/lib/returnTo.ts.
  - Reason: ADR 124
- Render every failure inline where it happened; AppShell's connectivity banner is the only app-level error channel, and App.tsx's route for a page that cannot be shown is the only error boundary.
  - Reason: PDR 031, ADR 063, ADR 104

# Conventions

- Scope ownership inside the query rather than in Python after the fetch.
  - Reason: ADR 034
- Return a whole collection from every read that returns one, and derive its per-row figures in a bounded number of statements rather than one per row.
  - Reason: ADR 091
- Fetch server data through TanStack Query in the page, hand it to reusable components, src/components/ui/ included, as props, and keep it in the query cache rather than long-lived component state.
  - Reason: ADR 088
- Keep page-view state, tabs and filters, in the URL rather than useState.
  - Reason: PDR 064
- Size a routed page to its content rather than the viewport height.
  - Reason: the page renders below AppShell's sticky header
- Declare a typing.Protocol attribute as a read-only property rather than a plain annotated field.
  - Reason: a plain field reads as settable to a type checker
