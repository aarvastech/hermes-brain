---
name: aarvas-us-deployment
description: Use when deploying the US AARVAS Care server.
version: 1.0.0
---

# AARVAS Care US deployment

## Environment (verified)
- Host: Contabo US Central, 209.145.59.147, Ubuntu 24.04, 4 vCPU, about 8 GB RAM. Hostname vmi3868432.
- SSH: key only. Key file ~/.hermes/secrets/contabo-us-ed25519 (private, never print). Root password login disabled.
- Firewall ufw allows 22, 80, 443. fail2ban on. Unattended upgrades on.
- Public: https://usa.aarvascare.com (app and /api) and https://auth.aarvascare.com (Keycloak realm aarvas-care). Certificates from Caddy (Let's Encrypt).
- Main domain aarvascare.com is not ours to change; leave it alone.

## Layout on the server
- /opt/aarvas/app: current main code (copied from git archive).
- /opt/aarvas/venv: Python environment.
- /opt/aarvas/api.env: API settings (CARE_PROFILE=us-pilot, DB and Keycloak URLs). Mode 600.
- /opt/aarvas/secrets.env: generated DB, Redis, Keycloak passwords. Never print.
- /opt/aarvas/state: API state files (JSON). Wiping it resets the data.
- /opt/aarvas/web: web build served by Caddy at /srv.
- /opt/aarvas/Caddyfile: both sites.
- Services: systemd aarvas-api (127.0.0.1:18200). Docker: aarvas-db (TimescaleDB), aarvas-redis, aarvas-mqtt, aarvas-keycloak (host network, 8081), aarvas-caddy.

## Profile
- CARE_PROFILE=us-pilot. File profiles/us-pilot.json in the repo. No sample people, staff, households or sign-in names. One app and one server for pilot and production (owner rule).

## Deploy procedure (API and web)
1. From the provider-platform checkout on origin/main: git archive --format=tar.gz HEAD to the scratch folder. Copy to /opt/aarvas/ with scp.
2. Stop aarvas-api. Unpack into /opt/aarvas/app (replace the old folder). Start aarvas-api. Wait about 10 s.
3. Check: systemctl is-active, journalctl has no Traceback, no-token call returns 401, openapi path count matches main.
4. Web: build with VITE_KEYCLOAK_URL=https://auth.aarvascare.com VITE_KEYCLOAK_REALM=aarvas-care VITE_KEYCLOAK_CLIENT_ID=aarvas-care-web VITE_API_BASE=/api. Unpack to /opt/aarvas/web, docker restart aarvas-caddy.
5. Live: usa app 200, /api no-token 401, auth realm 200.

## Pitfalls
- A profile list that is empty must be allowed by the loader (fixed in PR #74). A rejected profile makes the API restart in a loop; check journalctl first.
- Keycloak 24 rejects the --optimized flag. Use plain start with KC_PROXY=edge.
- Caddy cannot issue a certificate until the DNS A record resolves to 209.145.59.147. Wait a few minutes after a DNS change.
- Do not copy France's dev database password or its sample profile to the US server.
- Creating real accounts or records on the US server needs the owner's named approval for each account.
- Tool timeouts: long SSH jobs run as background processes with notify_on_complete.
- Creating a Keycloak user gives no app access. The API maps a sign-in name to a staff record through the profile's sign_in_names. A user with no mapping is refused at sign-in, so a reviewer or staff account needs both the Keycloak user and the mapping, and the mapping is a profile change followed by a redeploy.
- Never set the admin or database password in a command's visible text; generate it on the server and write it to a root-only file (umask 077) that the owner reads on the server.
- Do not start a server or Expo process with nohup or disown inside the terminal tool; the tool rejects the wrapper. Use background=true with notify_on_complete.
- Do not use pkill -f with a pattern that appears in your own command line; it kills the shell running it (exit -15). Kill by PID from ss or ps.