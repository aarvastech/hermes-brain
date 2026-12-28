# Building an Expo app with EAS (cloud) before store upload

Use this after the bundle ID is settled and merged to main. Builds only; uploads and store forms stay with the owner.

## Check the host first
- `java` and an Android SDK are needed only for a local Android build. A cloud build needs neither.
- iOS cannot be built on Linux. It needs a Mac with Xcode, or EAS cloud build with Apple signing set up interactively once.
- Check the Expo login before building: `~/.expo/state.json` holds the username and a session. Expo CLI reads it; no password is needed.

## Choose the Android build route with the owner before starting
- Cloud (EAS): no SDK on the host. EAS generates and keeps the upload keystore on its servers.
- Local: needs Java and the Android SDK installed on the host. The keystore stays on the host.
- Offer both, name the trade-off (where the signing key lives), and act only on the owner's choice. Do not switch route silently to finish faster.

## Output types
- `production` Android builds an AAB, which Play accepts. A phone cannot install an AAB.
- To test on a phone, run the `preview` profile (internal, apk). Send the owner the APK artifact link after it finishes.

## Steps
1. Add `eas.json` with `development`, `preview` (internal, apk) and `production` (Android app-bundle, iOS default) profiles. Set `cli.appVersionSource` to `local` so the version comes from `app.json`.
2. Link the project non-interactively: `npx --yes eas-cli@latest init --non-interactive --force`. It creates the Expo project under the logged-in account and writes `extra.eas.projectId` into `app.json`. Commit both files on a feature branch and open a PR. This is config only.
3. Android: `npx eas-cli build --platform android --profile production --non-interactive --no-wait`. With no keystore on file, EAS generates one in the cloud and keeps it on Expo's servers. Tell the owner, and ask them to back it up with `eas credentials`.
4. iOS: `--non-interactive` stops at "Distribution Certificate is not validated for non-interactive builds". The owner must run the same command once without `--non-interactive` on a Mac and sign in with the Apple developer account. Then the cloud build can run.
5. Pass the App Store Connect key to EAS through env vars, not flags: `EXPO_ASC_API_KEY_PATH`, `EXPO_ASC_KEY_ID`, `EXPO_ASC_ISSUER_ID`, set from the secrets env file.

## Public runtime config goes in eas.json, not .env
- Cloud builds do not read the local `.env`. Any `EXPO_PUBLIC_*` value the app needs must be in the build profile's `env` block in `eas.json` (for example `build.preview.env` and `build.production.env`). Public server addresses and client IDs are safe to commit. Secrets are not.
- Symptom: the first screen shows "Config: EXPO_PUBLIC_... is not set" on the phone. The app ran fine locally, so the local check missed it.
- Before handing any build to the owner for testing, check that the first screen has no config errors, or confirm the `env` block covers every `EXPO_PUBLIC_*` key in `.env`.

## Check the built artifact before sending it
- An APK is a zip. Download it and read `assets/index.android.bundle` (the JS bundle) for the expected server hostnames, and the `EXPO_PUBLIC_*` names for config.
- `AndroidManifest.xml` in an APK is binary, and its strings are stored as UTF-16. Count the scheme with `.encode('utf-16-le')`, not plain UTF-8.
- A config check that passes here does not prove the phone build works. It shows the values are compiled in. Sign-in still needs the on-device test.

## Checking status
- Use `npx eas-cli build:list --platform <android|ios> --limit 1 --non-interactive`. `build:view <id>` printed nothing on this host.
- Build time is 10 to 30 minutes. Poll with a short sleep plus `build:list`, or use a background process with notify.

## Pitfalls
- A cloud build reads the project's `app.json` and `eas.json` from the checked-out tree. If the Expo project link (`extra.eas.projectId`) or the profiles sit only in an unmerged PR, a non-interactive build stops with "EAS project not configured". Merge the config PR first, or check out the branch that has it, then rebuild. Name the config PR to the owner before merging it, because merging changes what main ships.
- EAS bumps `android.versionCode` in `app.json` on every production build, which leaves the tree dirty. Commit that bump on the build branch before the next branch switch, or the checkout fails with "local changes would be overwritten".
- Kill background build or dev-server processes by the PID the tracked job reports. A `pkill -f` pattern built from a common phrase (for example `expo start`) also matches the agent's own gateway process and ends the session.
- Do not wrap the build in `nohup`, `disown` or `setsid` in a foreground terminal call. The tool rejects it. Run it as a background process with notify.
- A `--no-wait` build returns a build ID before it finishes. It is not an error and not a result.
- The Expo Go warning is about development only. It does not block a production build.
- The `ITSAppUsesNonExemptEncryption` warning means App Store Connect will ask an export compliance question. Ask the owner the answer; do not add `false` to `app.json` by default. The usual answer for HTTPS-only apps is exempt, but the owner confirms it.
- Builds upload nothing to a store. Submission is a separate, owner-approved step.
- A production AAB built before the config fix has the same missing-config failure as the APK. Rebuild it after any config change, and say so before the owner approves an upload.
- Report known build problems to the owner before the owner tests. Do not send a download link and leave the problem for the owner to find.
