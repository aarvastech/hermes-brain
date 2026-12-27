# Building an Expo app with EAS (cloud) before store upload

Use this after the bundle ID is settled and merged to main. Builds only; uploads and store forms stay with the owner.

## Check the host first
- `java` and an Android SDK are needed only for a local Android build. A cloud build needs neither.
- iOS cannot be built on Linux. It needs a Mac with Xcode, or EAS cloud build with Apple signing set up interactively once.
- Check the Expo login before building: `~/.expo/state.json` holds the username and a session. Expo CLI reads it; no password is needed.

## Steps
1. Add `eas.json` with `development`, `preview` (internal, apk) and `production` (Android app-bundle, iOS default) profiles. Set `cli.appVersionSource` to `local` so the version comes from `app.json`.
2. Link the project non-interactively: `npx --yes eas-cli@latest init --non-interactive --force`. It creates the Expo project under the logged-in account and writes `extra.eas.projectId` into `app.json`. Commit both files on a feature branch and open a PR. This is config only.
3. Android: `npx eas-cli build --platform android --profile production --non-interactive --no-wait`. With no keystore on file, EAS generates one in the cloud and keeps it on Expo's servers. Tell the owner, and ask them to back it up with `eas credentials`.
4. iOS: `--non-interactive` stops at "Distribution Certificate is not validated for non-interactive builds". The owner must run the same command once without `--non-interactive` on a Mac and sign in with the Apple developer account. Then the cloud build can run.
5. Pass the App Store Connect key to EAS through env vars, not flags: `EXPO_ASC_API_KEY_PATH`, `EXPO_ASC_KEY_ID`, `EXPO_ASC_ISSUER_ID`, set from the secrets env file.

## Checking status
- Use `npx eas-cli build:list --platform <android|ios> --limit 1 --non-interactive`. `build:view <id>` printed nothing on this host.
- Build time is 10 to 30 minutes. Poll with a short sleep plus `build:list`, or use a background process with notify.

## Pitfalls
- Do not wrap the build in `nohup`, `disown` or `setsid` in a foreground terminal call. The tool rejects it. Run it as a background process with notify.
- A `--no-wait` build returns a build ID before it finishes. It is not an error and not a result.
- The Expo Go warning is about development only. It does not block a production build.
- The `ITSAppUsesNonExemptEncryption` warning means App Store Connect will ask an export compliance question. Ask the owner the answer; do not add `false` to `app.json` by default. The usual answer for HTTPS-only apps is exempt, but the owner confirms it.
- Builds upload nothing to a store. Submission is a separate, owner-approved step.
