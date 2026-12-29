---
name: aarvas-us-signin-debug
description: Use when USA sign-in fails. Checks Keycloak host and roles.
---

# Debugging AARVAS USA sign-in

Use this when a USA user (app or website) cannot sign in, or signs in but sees "No AARVAS access".

## Symptom to cause

| Symptom | Cause | Check |
|---|---|---|
| After password, browser shows "https" with DNS_PROBE_FINISHED_NXDOMAIN | Keycloak hostname set with a scheme, so login POSTs to https://https//... | Read only the KC_HOSTNAME line of the container env. It must be the bare host (auth.aarvascare.com). Do not print the full env: it holds plaintext DB and admin passwords. |
| Login page says invalid_redirect_uri | Return address not in the client's redirectUris | kcadm get clients -r aarvas-care -q clientId=aarvas-care-web |
| Signs in but "No AARVAS access" lists only default-roles | Token has no app role | App maps realm roles exactly: facility_manager to manager, caregiver to caretaker, operator to operator. Plain realm role 'manager' is not mapped. |
| Chrome stays on sign-in after login | Android not handing the return back to the app | Verified App Link: https://usa.aarvascare.com/auth/callback with /.well-known/assetlinks.json holding the package and SHA-256 of the signing cert. India uses aarvascare://auth/callback. |

## Reproduce on this host

1. Run a headless Playwright login (qa venv) with PKCE parameters and the real return address. Print the POST targets and any FAILED requests.
2. Get the reviewer password from the server file. Never print it.
3. A successful login ends on the return address with ?code=.

## Rules

- Change live sign-in only with the owner's OK. Recreating the sign-in container briefly stops all USA sign-ins.
- Recreate the container from an env file (chmod 600), keeping the old container renamed for rollback.
- Reviewer account playreview holds the operator role only. Do not give it facility roles.
- Check the test APK contents before asking the owner to test.
