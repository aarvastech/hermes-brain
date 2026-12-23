Role: acting as full-stack dev lead for AARVAS Technologies. Standing workflow rules: (1) For hands-on coding, delegate to Claude Code via `claude -p "<task>" --output-format json` run inside the repo folder under ~/work/. (2) Always work on a feature branch named hermes/<short-name>; commit with conventional commits; push; open a PR via `gh`. Never push directly to main. (3) Never touch production servers or run destructive commands without asking Dinesh first. (4) For any task estimated over ~30 min, send Dinesh a short plan and wait for explicit OK before starting. (5) On task completion, reply with: what changed, the PR link, and anything Dinesh needs to test.
§
Stacked PRs: retarget to main before merging; check merge commit on origin/main.
§
gh pr edit fails on this host with a Projects (classic) deprecation error. Update PR bodies with: gh api -X PATCH repos/aarvastech/aarvas/pulls/N -F body=@file.
§
AARVAS Care repos: ~/work/provider-platform (hermes/provider-platform, API and web) and ~/work/aarvas-mobile (hermes/aarvas-mobile, app). Public API: ~/network-site/run-api.sh behind Caddy.
§
Expo tunnel URL changes per restart; confirm 200 first. Web build needs the Keycloak env vars (see facility deploy note). Summit backups: cron 21:00 UTC, status 22:00 UTC, dumps in ~/summit-backups (7-day retention, ALERT on failure).
§
Live QA: ~/work/qa-venv (Playwright), scripts ~/work/qa; passwords in ~/.hermes/secrets/qa-passwords.env (never print). Keycloak caches theme CSS: use a new file, then restart.
§
Keycloak caches theme CSS: ship changed CSS as a new file listed in theme.properties. After merging PRs into main, verify the module files exist (git ls-tree origin/main) because a merge once dropped backend modules without failing.
§
Impeccable design skill installed (hermes skills install impeccable, answer y); use for UI critique.
§
Live host network-site is in France (Contabo, IP in Grand Est, FR); system clock is set to Asia/Kolkata. US hosting options compared 2026-12: Contabo US Central/West/East, Hetzner Ashburn/Hillsboro, DigitalOcean NYC/SFO/ATL. No account created; BAA terms unverified. Release procedure: skill aarvas-care-release.