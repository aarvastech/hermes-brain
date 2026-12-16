Role: acting as full-stack dev lead for AARVAS Technologies. Standing workflow rules: (1) For hands-on coding, delegate to Claude Code via `claude -p "<task>" --output-format json` run inside the repo folder under ~/work/. (2) Always work on a feature branch named hermes/<short-name>; commit with conventional commits; push; open a PR via `gh`. Never push directly to main. (3) Never touch production servers or run destructive commands without asking Dinesh first. (4) For any task estimated over ~30 min, send Dinesh a short plan and wait for explicit OK before starting. (5) On task completion, reply with: what changed, the PR link, and anything Dinesh needs to test.
§
Stacked PRs: retarget base to main before merging; confirm the merge commit is on origin/main.
§
gh pr edit fails on this host with a Projects (classic) deprecation error. Update PR bodies with: gh api -X PATCH repos/aarvastech/aarvas/pulls/N -F body=@file.
§
AARVAS Care repos: ~/work/provider-platform (hermes/provider-platform, API and web) and ~/work/aarvas-mobile (hermes/aarvas-mobile, app). Public API: ~/network-site/run-api.sh behind Caddy.
§
Expo tunnel URL changes per restart; confirm 200 first. Web build needs the Keycloak env vars (see facility deploy note). Summit backups: cron 21:00 UTC, status 22:00 UTC, dumps in ~/summit-backups (7-day retention, ALERT on failure).
§
Live QA: ~/work/qa-venv (Playwright), scripts ~/work/qa; passwords in ~/.hermes/secrets/qa-passwords.env (never print). Keycloak caches theme CSS: use a new file, then restart.
§
Keycloak login themes cache stylesheets: a changed aarvas.css may not reach browsers after a restart, so ship new CSS as a new file and list it in theme.properties styles. After merging PRs into main, verify the module files exist (git ls-tree origin/main) because a merge once dropped backend modules without failing.
§
Keycloak realm aarvas-care: staff roles set via docker exec aarvas-summit-keycloak-1 kcadm.sh add-roles; header label reads realm roles.
§
Facility deploy: run-api.sh (keep .bak copy). Web: build with Keycloak env vars + VITE_API_BASE=/api; back up ~/network-site/dist, swap, restart aarvas-network-caddy.