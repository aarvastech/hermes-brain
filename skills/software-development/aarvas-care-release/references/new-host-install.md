# New production host install (AARVAS Care)

Use this when a second server (for example a US host) gets the same stack as the reference host. Steps run in this order; each one has the failure it prevents.

## 1. Harden SSH first, with a verified key login
- Confirm key login from a second session before changing anything.
- Put the settings in a drop-in, then check the effective value: `sshd -T | grep -E '^(permitrootlogin|passwordauthentication) '`.
- Cloud images ship a file such as `/etc/ssh/sshd_config.d/50-cloud-init.conf` that sorts before a `99-` drop-in and wins. Name your drop-in `00-` or edit the cloud file, then check again.
- Run `sshd -t` before `systemctl reload ssh`.

## 2. Firewall
- `ufw` allow 22, 80, 443 only; default deny incoming.
- Docker publishes ports through its own rules and bypasses ufw. Bind every internal service to loopback: `-p 127.0.0.1:5432:5432`, the same for Redis, MQTT and the API. Check with `ss -tlnp`.

## 3. Base services (Docker, localhost only)
- Database: `timescale/timescaledb:latest-pg16`, with a generated password.
- Redis: `redis:7-alpine redis-server --requirepass <generated>`.
- MQTT: `eclipse-mosquitto:2` with a mounted config (`listener 1883 127.0.0.1`, `allow_anonymous false`). Start it with `-d`; a foreground `sh -c` wrapper hangs the terminal tool.
- Generate every password on the server, write them to a root-only env file (`umask 077`), and never print them or paste them into chat.

## 4. API
- Ship a clean archive, not a clone: `git archive --format=tar.gz -o x.tgz HEAD` from the checked-out origin/main, then `scp` it. The archive has no local secrets and no virtualenv.
- Install `python3.12-venv` first; `python3 -m venv` fails without it.
- `pip install -e .` prints a setuptools warning about editable installs. It is harmless if the import check passes.
- Before restarting the unit with a new `CARE_PROFILE`, run the import with that profile and a fresh empty state dir: `CARE_PROFILE=<id> CARE_STATE_DIR=$(mktemp -d) python -c 'import aarvas.applications.care.coordination.api'`. The profile loader treats an empty list as a missing required key (`_req` rejects `[]`), so a profile with no people, areas or staff fails at startup. Fix the loader to accept empty collections; do not add placeholder people to pass the check.
- Verify: `python -c 'import aarvas.applications.care.coordination.api'`, then count `openapi.json` paths. The count must equal the reference host (365 at main `a71caab`). A different count means a missing module.
- Run as a systemd unit bound to `127.0.0.1:18200`, with the env file at mode 600 and `AUTH_DEV_BYPASS=false`. Do not copy the reference host's env file; it carries a dev database password.

## 5. Web build
- Build in a checkout that already has `node_modules` installed. A fresh archive or worktree fails at `rollup/dist/native.js` with MODULE_NOT_FOUND.
- Build with the new host's public Keycloak URL, then grep the bundle for that host name to confirm.

## 6. Caddy
- Serve the build from `/srv` with `try_files {path} /index.html`. Proxy `/api/*` to `127.0.0.1:18200` with `uri strip_prefix /api`. Keep the same security headers as the reference host.
- Add the sign-in host block in the same Caddyfile, even before its DNS record exists. Let's Encrypt validates on first request; a failure is retried automatically once the name resolves. Check `docker logs aarvas-caddy | grep 'certificate obtained'`; do not re-issue by hand.
- Caddy runs with `--network host` so it reaches loopback services.

## 7. Keycloak 24.0.3
- Env names: `KEYCLOAK_ADMIN` and `KEYCLOAK_ADMIN_PASSWORD`. The `KC_BOOTSTRAP_*` names belong to Keycloak 26.
- Command: `start`. `--optimized=false` is not a valid flag (the container crash-loops with "Unknown option").
- Behind Caddy: `KC_PROXY=edge`, `KC_HOSTNAME=https://<sign-in host>`, `KC_HTTP_HOST=127.0.0.1`, `KC_HTTP_PORT=8081`.
- Give it its own database and role on the shared Postgres.
- Create the realm, roles and client with `kcadm.sh` inside the container. Realm roles must match the strings the code checks: grep the repo for role names before creating them.
- Client: public, PKCE S256, redirect and web origin limited to the app host.

## 8. Verify before calling it done
- `systemctl is-active` reports `active` while a unit restarts in a crash loop. Check the HTTP result and `journalctl -u <api unit> -n 40` as well.
- Before the first switch to production data, clear any state folder created by test or seeded runs. A host that starts with seeded people is not a production host.
- `curl http://127.0.0.1:8081/realms/<realm>` returns 200 locally.
- The public app returns 200; `/api/app/me` returns 401 without a token; `/api/openapi.json` has the expected path count.
- `journalctl -u <api unit>` has no Traceback.
- The reference host keeps running until the new host passes these checks.

## Do not block install on these
- DNS records: install and API checks work on the IP address. Only the TLS issuance step needs the name.
- User accounts: create none until the owner names each person and role.
- Backups and data copy: separate approved steps.
