---
name: full-stack-developer
description: Use when building a feature across data, API and client.
---

# Full-stack developer

## When to Use

Use this when a feature spans the database, the API, the web or mobile client, and the tests. It sets the order of work, the stack conventions for AARVAS, and what must be checked before calling a feature done.

## Order of work

0. **Read the whole brief before planning.** Read every section of the requirement document, in chunks until the end, and map each section and each end-to-end use case to a planned item. A plan written from the first few hundred lines silently drops later sections (dementia rules, AI vision, reporting); the owner then has to point them out.
0a. **Trace the production read path first.** Before building a screen, confirm which store and API the screen will read in production, and confirm that store already receives the real events. A screen built on generated seed data cannot be connected to real events later without a rewrite. If the event pipeline already exists, reuse it and build the screen on top.
1. **Data model first.** Write the schema change as a versioned migration with an upgrade test on the previous schema and on a fresh database.
2. **Core logic next, with no HTTP.** Rules, state changes and access checks live in the service layer and are tested directly.
3. **API route third.** Thin: parse input, call the service, map errors to stable codes, never return stack traces. Declare the roles for each route. Default deny.
4. **Client last.** Call the API only. No business rules in the client. Show loading, empty, error and conflict states. Show the source and mode label of any data that is not live.
5. **Tests at each layer,** plus one journey test that crosses all of them.

## Stack conventions for AARVAS

- Backend: Python, FastAPI, SQLAlchemy (async), Alembic-style versioned migrations per module, pytest. PostgreSQL is the target database; SQLite is for fast tests only and must be backed by a PostgreSQL run before sign-off.
- Web: React, TypeScript, Vite, Vitest. Leaflet for maps, with tiles off by default.
- Mobile: Expo (React Native) for iOS and Android. Build with EAS. Same API contract as the web app.
- Auth: Keycloak OIDC. The API verifies JWTs against the realm JWKS and requires the audience.
- Infrastructure: Docker Compose per environment. Private network for data stores. Reverse proxy is the only public entry.

## Done means

- Migration applied and tested on PostgreSQL.
- Route and role tests pass, including a wrong-role denial.
- Every write writes one audit row, tested.
- Race and failure tests for multi-step writes.
- Frontend tests and a production build pass.
- Ruff or the project linter is clean on changed files.
- Evidence is saved with the commit hash it ran against.
- A test workflow in the repo runs the suite on every pull request, and its first green run has been read with skip reasons checked. A workflow that has never run is not a control.
- Multi-step writes have race and failure tests. See references/concurrency-and-failure-tests.md.

## Publishing a branch

For merging stacks into main, and for GitHub 403 errors, see references/stacked-prs-and-github-access.md.

1. Commit with a conventional message. Push with `git push -u origin <branch>`.
2. Open the PR against the parent branch when it is stacked, and keep it a draft until the owner reviews it: `gh pr create --draft --base <parent> --head <branch> --body-file <file>`.
3. Write any PR body to a file first, then pass `--body-file`. Inline shell quoting breaks on multi-line text with backticks and quotes.
4. If `gh pr edit` fails with a Projects (classic) GraphQL error, update the body through the REST endpoint: `gh api -X PATCH repos/OWNER/REPO/pulls/<n> -F body=@<file>`.
5. Confirm the PR head matches the pushed head with `gh pr view <n> --json headRefOid`.
6. When a sibling PR lands on main and a second PR now reports a conflict, merge `origin/main` into the second branch rather than rebasing it. Resolve the conflicted files keeping both sides' intent (access rules from one, navigation or layout from the other), then rerun the full backend and web suites before merging. Two PRs that edit the same access or navigation code merge cleanly in git and still break tests, so the suite result is the check, not the merge result.

## Pitfalls

- A pull request stacked on another must be rebased when the base changes. Rerun the tests after the rebase.
- A stacked child needs its parent's latest head in its history before its tests mean anything. Check with `git merge-base --is-ancestor <parent-head> <child-head>`.
- A generated file tracked in git causes noise and merge conflicts. Keep `__pycache__`, `.venv` and build output out of git.
- Do not put secrets, real data or hardcoded URLs in the repo. Use environment configuration.
- Client code must not decide access. The server decides; the client only hides what the server already refuses.
- Give each concurrent run its own working tree (`git worktree add <dir> <branch>`). Two runs in one tree commit into each other's branch and leave half-applied edits.
- Stacked branches: confirm the parent's latest head is an ancestor of the child before trusting the child's tests, and rerun the tests after every rebase.
- A client PR that calls routes from an unmerged backend branch cannot work against main. Say so in the PR body and state the merge order (backend first, then client), and do not merge the client first.
- A chained shell command stops at the first failure only if each step is joined with `&&`. A `;`-joined step after a failed `cd` or `checkout` runs in the wrong directory, so a later `npm install` or merge can act on the wrong branch. Use an absolute path or the tool's `workdir` parameter for each step that changes files.
- Do not commit or switch branches in a checkout that holds someone else's uncommitted generated files. Clear them first, or use a fresh worktree.
- Web and mobile clients of one product must call the same API prefix and contracts. Check route parity before building phone screens. A phone app that calls an older API shows different data from the web, which is hard to fix after both ship.
- When a feature has a demo mode, keep the demo as a data source behind the same contract, not a separate code path. Switching from demo to live then changes configuration only.
- Before writing a client adapter, call each endpoint it will use against a local run and read the real keys. A client written against an assumed shape fails silently (empty lists, undefined fields), and the tests written from the same assumption pass.
- A client screen whose backend route does not exist must not ship as live. Either build the route first, or hide the screen and skip its tests with a TODO that names the missing route. Never delete the tests.
- A route for an action the backend cannot perform yet returns 422 with a clear message. Do not accept the request and fake the result.
- Role-based visibility is enforced on the server. The client's tab table only hides what the server already refuses. Test the server refusal for each role that must not see an action.
- A screen that does not draw a field still receives it. Scope each role's response as an allow-list of fields on the server, and check the raw JSON for every role with curl: no forbidden key may appear, not only in what the screen shows.
- Free-text notes default to private. Share a note with a family role only when a per-item flag is set. Vitals and clinical fields reaching a family role are a disclosure decision: confirm the consent scope before exposing them.
- An empty state must say why it is empty. "No open alerts" or "None scheduled" shown while the source is not connected reads as a clean status. Show "not on the platform yet" when the data source is missing, and "none" only when the source answered with no rows. A 404 from an old route must never render as an empty list.
- Fields a safety gate checks (for example a data-mode value that an AI gateway tests) are configuration, not display text. Renaming them to remove a word weakens the gate. Change display strings only.
- A production-grade app shows no demo, sample or synthetic labels in responses or UI. Scan the API output and the built bundle for those words, and also check internal names that leak into data fields.
- Client role names must match the identity provider's realm roles exactly. Grep the client's role map and the realm before creating roles.

## Product naming and identifiers

- App-facing names, bundle IDs, Android packages, URL schemes and stored-key names carry the product name only. Internal workstream or project names do not appear in them. Grep the mobile and web trees for the internal name before each commit.
- A URL scheme is set in two places: `app.json` and any constant in the code. Change both together, then grep for the old value.
- A bundle ID is permanent once published. Get the owner's explicit approval for the final ID before any store registration, and note that the ID is pending until then.
- Renaming an app does not rename backend contracts (API paths, realm names, environment variable names). Leave those unchanged, and list them as a separate approved change when they must move.
- A new redirect scheme needs a matching redirect URI in the identity provider's client config. Flag it as a backend change.

## Mobile test runs

- Jest's default 5-second timeout can fail a heavy screen test under load. Rerun once before treating it as a regression, and raise the limit for that single test only if the rerun fails too.
- Read the exit code of the real test command, not the exit code of a pipeline. A pipeline reports the status of its last filter, so run the test command alone and capture its output to a file.
- Do not clean up background processes with `pkill -f <pattern>` when the pattern appears in your own shell command. It kills the shell running the cleanup.

## Demo-only scenarios

- A demo scenario is buildable. Gate demo-only rules and data to a demo profile by configuration, off everywhere else, and record their status ("unsigned, demo only") in the stored rule record and internal docs.
- Do not stall a demo build over clinical sign-off. The sign-off gate protects real people: no alert or escalation fires for a real resident on an unsigned rule.
- Demo wording stays out of anything a user or API caller sees: screens, notifications, API responses, store listing. Scan responses and the bundle for demo, synthetic, simulated and sample. Internal file names and code comments may say demo.
- Keep screens clean. No repeated disclaimer banners on every screen.

## Documents for signature

- A signable form carries the company logo header, a reference and version, the items with blank decision space, questions, the signer's details, and a signature and date block. Add no status box or internal commentary unless the owner asks for it. Recipe: `pdf` skill, `references/signable-forms.md`.

## Autonomy

- Proceed with ordinary development without waiting for approval: code, tests, branches, draft PRs, docs, local infrastructure on the existing host.
- While a job you started is still running, keep waiting on it and reading its result; do not end the turn to report status and stop. Between reports, keep executing the queued items that need no approval. A message that only states status, with no tool call behind it, is idle. Ask only the one question that blocks the next item, and do that item while the question is open.
- When the owner approves a multi-phase build, run the phases in one sequenced job with a stop-on-red gate, and read each phase's result before the next starts. Do not end a turn on a summary while queued phases remain; a stop is only allowed for an approval that blocks the next phase, a failing gate after one fix attempt, or the owner's explicit stop.
- Estimate effort in agent and coding-agent time (runs, tests, browser passes), not in human-developer days, unless the owner asks for human effort.
- A background-job notice reports that a job finished, not what it found. Open the result file and check its timestamp before reporting its outcome, and do not repeat an old result as new.
- Stop and ask only for: purchases or new paid services, changes to production servers or live DNS, destructive operations on data, and account or credential changes (adding scopes, creating accounts, rotating secrets). Report the exact action needed and continue with everything else.

## Parity with an existing module

- When the owner asks for a new module to look and behave like an existing one, reuse that module's page components and layout. Reuse, do not fork: a variant screen is the shared component with configuration. Copying the component creates two layouts that drift apart. Before reporting, compare both modules side by side at desktop and phone width; a shared style name alone is not parity.
- Before building a hierarchy, map the owner's words to the structure the reference uses, and state the mapping. A level the reference's click path does not contain is removed from the path, not kept as a label, unless the owner says otherwise. The click path defines the hierarchy.
- A shared or customer login mapped to an existing staff record shares that record's audit trail. Tell the owner before mapping, and offer a separate record if attribution matters.
- Each value appears on one screen only. A parent screen (ward, block, household) carries its own facts and a row of small child tiles: name, slot, one status pill, one summary line. The child's detail (vitals, medicine, food, camera) lives on the child's own page. Repeating a child's readings on the parent page creates two copies of one value that drift apart and bury the parent's facts.
- Keep child tiles small enough that a page of them scans in one glance. A tile that holds a full record is a page, not a tile; move the content to the child page and link the whole tile there.

## Screen design review

- Load the `impeccable` skill before critiquing, polishing or auditing any screen: it provides the critique, layout, polish and audit playbooks (`critique`, `layout`, `polish`, `audit`) and the anti-pattern list. Then load `mobile-ui-review` for the device check. Run the playbook against the rendered page at 1280px and 390px, not against the source code.
- Apply the project's brief first: the owner's wording rules and the one-value-per-screen rule win over generic design advice. Report which design findings were applied and which were rejected, with the reason.

## Output format

- What changed, by layer (data, core, API, client)
- Tests run, with exact summary lines and commit hash
- What is simulated, sandbox or live
- What is not verified
