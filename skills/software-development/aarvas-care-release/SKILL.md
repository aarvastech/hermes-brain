---
name: aarvas-care-release
description: Use when gating or deploying AARVAS Care PRs to live.
version: 1.0.0
---

# AARVAS Care release (gate, merge, deploy)

Only merge and deploy after the user's explicit approval for that PR. Never push to main directly.

## Gate (once per deploy)
During a build, run only focused tests (`-k <area>` on the changed files). The full gate below runs once, at the end, on the final commit.

1. Backend, in the PR's worktree: `PYTHONPATH=. timeout 3600 .venv-linux/bin/python -m pytest tests/coordination tests/private_feed -q -p no:cacheprovider`. Takes 25-43 min. Use a 3600 s timeout; a 2600 s timeout returned exit 124 on a passing run. Check the exit code, not just the summary line.
2. Web: in presentation/web, `npx vitest run` then `npx tsc --noEmit`.
   - Run both yourself on the final commit. A worker's report of "type check clean" has been wrong, and a single unused variable in a test file fails `tsc` even when every test passes.
   - A worktree created with `git worktree add` has no `node_modules`. Run the web commands from a checkout that has them installed, or install in the worktree first.
3. If one web test fails on timing (for example a dashboard spinner timeout), run that file alone. If it passes, rerun the full web suite once. Merge only on a clean full run.
   - A render test that reads `document.body` text before loading ends can scan a half-rendered page. The failure reads `expected <div class="spinner"> to be null`. Fix it in the test: `waitFor` the spinner to be gone before reading the page. Never loosen the banned-word list to get green.
   - A test-only fix on the PR branch needs a commit and push before the merge, and a full web rerun. The backend gate can be skipped only when no backend file changed.
   - The flake moved between files on two consecutive full runs. Fix every render-and-scan test that reads text, not just the one that failed.
4. Root `tests/` files (test_rules, test_unit_status, test_notify and similar) already fail on main. Do not count them as a regression, but say so in the report.
5. The mobile app has its own gate: in presentation/aarvas-mobile, `npx tsc --noEmit` and `npx jest` (about 491 tests in 19 suites). Run both on the final commit when a mobile file changed.

## Merge
- `gh pr ready N && gh pr merge N --merge --subject "Merge PR #N: ..."`. Check `gh pr view N --json mergeable` first. Then `git fetch` and confirm the commit is on origin/main.

## Deploy
- API: copy `~/network-site/run-api.sh` to `run-api.sh.bak-<tag>`. In `~/work/main-check`, check out origin/main detached, kill the listener on 18200, then `cd ~/network-site && nohup bash ./run-api.sh`. Verify: `/api/openapi.json` has routes, `/api/app/me` returns 401 without a token, and the log has no Traceback.
- Web: in `~/work/provider-platform/presentation/web` on detached origin/main, `VITE_KEYCLOAK_URL=https://auth.network.aarvastech.com VITE_KEYCLOAK_REALM=aarvas-care VITE_KEYCLOAK_CLIENT_ID=aarvas-care-web VITE_API_BASE=/api npx vite build --outDir <scratch>/web-<tag>-live`. Back up `~/network-site/dist` to `dist.bak-<tag>-<time>`, swap in the new build, then `docker restart aarvas-network-caddy`.
- Live check: `~/work/qa/role_checks.py` (manager, nurse, caretaker, doctor, family sign-in, no page errors) and `facility_live_signin.py`. Both check a sample of pages for banned words, not every screen; the wording scan is the tests' job.

## Rollback
Restore the backed-up dist folder and run-api.sh, then restart the API and Caddy.

## Pitfalls
- A live check that writes data (for example creating a staff record) needs the user's explicit OK. Read-only checks are fine.
- Screen text must avoid demo, sample, simulated, synthetic, test, lab and live. Run a wording scan before the gate passes.
- Each phase is a fresh worktree from the current origin/main, created after the previous phase merges. Writing a build brief does not start the build: launch the build in the same tool call, then confirm with `git worktree list` and `ps` before reporting it started.
- A background command with `timeout N` returns exit 124 when N expires even if the tests printed a summary. Read the exit code, and rerun with a larger timeout instead of accepting the summary.
- The live web app does not expose its Keycloak token to page JavaScript (`window` and storage hold nothing usable). To make one API call as a signed-in role, capture the `Authorization` or `X-Dev-Authorization` header from the page's own `/api/` requests with `page.on("request")`, then reuse it with `page.request`. Use this only for an action the owner has approved by name.
- A form can lack a control the API supports (for example the staff edit form has no Active toggle). Confirm the control exists before a UI-driven live write; if it does not, say so and use the API call the owner approved, naming the record.
- Verify the write by reading the list back through the same API, not by the success banner. A banner can appear while the row is absent or unchanged.
- Before reporting a deploy, click each new screen from the live menu as the role that owns it, at phone width. A feature that loads by URL but has no menu entry passes URL-based walks and still looks missing to the owner.
- Live-site checks that read or act through the page's API, and the recipes for filling React forms in Playwright, are in references/live-verification.md.
- Before reporting a build as done, check its own result file and its PR. A brief written but never launched looks identical to a finished run until `ps` and the result file are checked.
- Install steps do not depend on DNS records or user accounts. Start them when the owner asks to install; block only the TLS and sign-in steps on the records they need. Waiting on a record that the install does not use stalls the work for no gain.
- A server command that needs an approval prompt blocks until the owner answers, and an unanswered prompt times out after about five minutes. Do not retry it. Batch the privileged steps into one command the owner can approve by name, and state what it changes.
- A new production host has its own install order, Keycloak 24 settings and localhost-binding rules: see references/new-host-install.md.
- A delegated coding run's summary is a claim. Before reporting it, check that the PR exists and is a draft or open on the stated branch, that the branch has the commits, and rerun the new tests yourself. A run that finishes in seconds with a long build is a sign the output is not what it claims.
- A static page served under a single-page app catch-all needs its own route in the reverse proxy config, placed before the catch-all. Otherwise the catch-all returns the app shell with 200, and a check on status code alone passes. Back up the config, validate it, reload, then check the page body for its own title text.
- Mail-provider login failures (535) can be an IP block after repeated failed attempts, not a wrong password. Test one login from the server, stop after the second failure, and tell the owner to check the provider's block and third-party access settings before any further retries.
- One build and one profile per deployment. Pilot and production are the same app; do not create a separate pilot profile or build. The only difference between hosts is the data entered after install, so a production host starts with an empty state.
