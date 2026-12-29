# Android verified App Link for an OIDC sign-in return

Use when the sign-in return must reliably open the app on Android. A custom scheme (`myapp://auth/callback`) can stay in the browser after the identity server redirects to it. A verified https App Link is routed to the app by the OS once the domain confirms the app. Prefer the verified link for the USA-style https return; keep the custom scheme only for a region where it is proven on device.

## Steps
1. **App config (`app.json`, android):** add an `intentFilters` entry with `autoVerify: true`, `action: VIEW`, `category: [BROWSABLE, DEFAULT]`, and `data` with `scheme: https`, `host: <the sign-in return host>`, `pathPrefix: <return path>`. Keep the existing custom scheme entry too.
2. **Get the signing fingerprint from the built artifact:** download the preview or production APK and run `scripts/apk_signing_sha256.py <apk>` (or `apksigner verify --print-certs` if build-tools exist). Do not read `META-INF/*.RSA`; the modern signature has none.
3. **Write `assetlinks.json`:** `relation: ["delegate_permission/common.handle_all_urls"]`, `target.namespace: android_app`, `target.package_name` = the Android package, `target.sha256_cert_fingerprints` = the fingerprint(s), uppercase colon-separated.
4. **Publish it at `https://<host>/.well-known/assetlinks.json`**, served as `application/json`, HTTP 200, no redirect. Confirm with `curl -sD - <url>` and check `package_name` after parsing the JSON.
5. **Add the Play app-signing fingerprint too.** Play re-signs store builds with its own app-signing key, so an upload-key-only file verifies the test APK but not the store build. Copy the SHA-256 from Play Console, Setup, App integrity (App signing certificate), and append it to the same array.
6. **Redirect URI on the identity server:** add `https://<host>/<return path>` to the client's `redirectUris` (see sign-in-redirect-check.md). A wildcard `https://<host>/*` already covers it, so the explicit entry is for clarity, not a new opening.
7. **Build a new APK, then uninstall the old app on the device before testing.** Android caches link verification per install, so an old install can keep the old result.

## Checks the host can run
- Parse `assetlinks.json` locally and confirm the package name and fingerprint match the APK.
- Confirm the intent filter in the built manifest (UTF-16 search, see eas-builds.md).
- Run the headless-browser login probe. It proves the server half only; the phone hand-off needs the device.

## Pitfalls
- A verification file that names the upload key but not Play's app-signing key passes every host check and still fails on a store install.
- A `pathPrefix` mismatch between `app.json` and the redirect URI sends the return to the browser. Compare them character for character.
- Writing the `.well-known` file into the web app's build folder can be overwritten on the next deploy. Place it where the deploy keeps static files, or verify it after each deploy.
