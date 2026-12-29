# Checking an OIDC mobile sign-in on the host, before the owner tests

Use this to test the identity-server half of a mobile sign-in (PKCE, custom URL scheme return) without a phone. It proves the server accepts the login and issues the return redirect. It does not prove the phone hands the redirect back to the app; that needs the device.

## Probe the client's accepted return addresses
- Read the client's `redirectUris` from the identity server's admin CLI (Keycloak: `kcadm.sh get clients -r <realm> --fields clientId,redirectUris,publicClient`). Log in to the admin CLI with `kcadm.sh config credentials` first; an expired session prints "Session has expired" for every realm.
- A redirect URI that is not in that list is rejected with `invalid_redirect_uri`. Keycloak writes this as a WARN `LOGIN_ERROR` line in the container log, and the line names the exact URI refused. Grep the log for `LOGIN_ERROR` before changing anything.
- Send a request to the authorization endpoint with a valid S256 `code_challenge`. A 302 whose `Location` starts with the app's scheme is accepted. An `invalid_request` about `code_challenge` means the probe's challenge was missing, not that the redirect was refused.

## Run the login in a headless browser
- Generate a verifier and its S256 challenge, build the authorization URL with the app's exact `client_id`, `redirect_uri`, `scope` and `code_challenge`.
- Fill `#username` and `#password` from a 600-mode secrets file read inside the script. Never print the password or pass it in a URL.
- Click `#kc-login`. After a successful login the page navigates to the app's scheme and Chromium reports `chrome-error://chromewebdata/`. That is the expected end state on a host, because the host cannot open the app's scheme. Record it as the server half passing.
- Use a reviewer or QA identity only. Never sign in with a real owner or family account for a probe.

## What the result does not prove
- Whether the phone catches the redirect. Check the app's intent filter for the scheme in the built manifest (UTF-16 search, see eas-builds.md) and the on-device sign-in result.
- A device that stays on the browser after the server login succeeded means the OS did not route the return to the app. That is a device routing problem, not an identity-server problem. Move the return to a verified App Link (references/android-app-links.md) instead of re-probing the server.
- Whether the app's own discovery and token exchange work. Those run in the app, so only the device run covers them.
