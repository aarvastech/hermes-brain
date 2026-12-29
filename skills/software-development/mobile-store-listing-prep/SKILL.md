---
name: mobile-store-listing-prep
description: "Use when preparing an Expo app for Apple or Play listing."
version: 1.0.0
license: MIT
metadata:
  hermes:
    tags: [expo, app-store, play-store, bundle-id, privacy-policy, data-safety]
    category: software-development
---

# Mobile store listing preparation

## When to Use
An Expo app is about to be registered in App Store Connect or Google Play Console, or its names, identifiers or store text are being changed. Read the always-on rules before editing any identifier.

## Always-on rules
- **Product names are brand names.** App-facing names, slugs and URL schemes use the company's product name from its brand material (for example "AARVAS Care"), never an internal project or codename. Internal module names may stay, but nothing a user or store reviewer sees may use them.
- **Bundle identifiers are permanent once published.** Apple and Google treat a changed identifier as a new app. Get the owner's explicit decision before setting or changing one, and record it in the decision log. Compare the identifier in each store record with the one in app config before any upload: Apple cannot rename a bundle ID, so a mismatch means creating a new App ID and app record, and the old one stays unused.
- **Check that the scheme matches.** The URL scheme in `app.json` and the hardcoded scheme in app code and the auth redirect must be identical. A mismatch breaks sign-in only on the device, which tests on a simulator may not catch. Grep the source for the old scheme string before any build.
- **Prefer a verified https App Link for the Android sign-in return.** A custom scheme can leave the browser on the sign-in page after a successful login, and the host cannot show that. A verified App Link is opened in the app once the domain's `assetlinks.json` names the app's signing certificate. See references/android-app-links.md.
- **Identity-provider redirect URIs must allow the new scheme.** Add the scheme to the sign-in client on the identity server before the app is tested on a device. This is a server change and needs approval. Find the refusal in the identity server's event log first (Keycloak `LOGIN_ERROR` with `error=invalid_redirect_uri` names the exact URI refused), so the owner approves a specific string.
- **Store claims match the build.** Any feature shown as live must work in the build. Demo-only or simulated features stay out of the store build (gated off by configuration), and the listing claims no integration that is not live. Do not put demo or synthetic labels on screens or in listing text; keep such notes in internal docs only.
- **Never enter, paste or commit store credentials.** The owner signs in to Expo, Apple and Play, creates the signing material, and uploads. Hermes prepares checklists and text only.
- **Secret files live in the agent's private secrets folder (mode 600), never in the repo, GitHub or chat.** The owner copies the file to the host, and the agent confirms it is present and parses. See references/store-api-checks.md.
- **A store reviewer account gets the role the owner names, never a role picked from code.** Ask which app role the reviewer needs (for example "application manager" versus a facility role), then check the app's realm-to-app role map before assigning it. A realm role the map does not name gives the "No access" screen even when the account is set up correctly. Assigning a role the owner did not name is a change to a live account and needs approval first.
- **Both platforms use the same identifier unless the owner says otherwise.** Apple and Play each treat a changed identifier as a new app. When the owner picks one ID, change both platforms' config together in one PR, and confirm the store records match before the first upload.

## Procedure
1. **Confirm the names and identifiers** with the owner, in writing: display name, slug, iOS bundle ID, Android package, URL scheme. Replace all old identifiers in `app.json`, README, store checklist, auth and config files.
2. **Grep the whole app for the old values** (names, scheme, package, old slug, storage keys tied to the name). The scheme must be one string everywhere: `grep -rn "APP_SCHEME\|aarvas://\|<old-scheme>://" src app.json`, matching the identity client's redirect list. Exclude `node_modules` and lockfiles. Leave backend contract names (API paths, realm names, environment variable names) unchanged unless the owner has approved a backend change.
3. **Run the full app check** (typecheck, lint, unit tests). Tests that render full screens can exceed Jest's default 5-second per-test timeout under load. Set a per-test timeout on those render-heavy tests. Do not rerun until green.
4. **Verify each app's exit code,** not just the test summary line. Keep the output in the repo under `docs/`.
5. **Privacy policy URL:** a public HTTPS page that opens without login and at a stable address. The page must describe what real users' data the app collects today, and which features are switched off in the store build. Internal seed-data notes stay out of the user-facing policy, but the policy must still be accurate about real data. Legal review happens before publication.
6. **Data safety (Play) and privacy labels (Apple):** answer them from the code and the policy, and make sure both match. Account data, health-related data, device data and location each need an answer.
7. **Listing text and screenshots:** only show what the build does. Screenshots show no demo or synthetic labels on screen. Do not use a screenshot of a feature that is not in the build.
8. **Verify store access read-only before any upload.** Run the App Store Connect and Play checks in references/store-api-checks.md. Report the bundle IDs they return.
9. **Build through EAS cloud** (references/eas-builds.md). Android builds need no local SDK. iOS needs the owner's one-time interactive credential setup on a Mac. Check the host and the Expo login before promising a build.
10. **Report what is not verified:** no device run, no store submission, no live sign-in, no legal review.

## Pitfalls
- **Check the host's virtualisation before proposing an Android emulator.** Run `ls /dev/kvm` and `grep -cE 'vmx|svm' /proc/cpuinfo`. Without KVM the emulator runs unaccelerated and is too slow to test sign-in, so offer the owner's Mac (Android Studio emulator) or a cloud device service, and say which check the host cannot do.
- **Test everything the host can reach before asking the owner to test or approve.** Inspect the built artifact, probe the sign-in endpoint and its client redirect list, read the identity server's log, and run the sign-in through a headless browser (references/sign-in-redirect-check.md). Use a non-production identity or the local API for any check that changes state. Ask the owner only for what the host cannot reach (the physical device, their own account, a production change), and say which check is missing.
- **Run the same checks as the owner before a server change.** A redirect-URI or client change on the live identity server is an owner-approved action, but the approval request must name the exact string and show the probe result that proves it is the cause.
- **Re-run the gates after a delegated coding run.** A delegate's summary of type-check and test results is a self-report. Run the type check and test command in the repo yourself and quote their exit codes and totals.
- **Do not merge a PR only to unblock a build without naming it.** A cloud build reads the config committed on its branch or on main. If a config PR must land first, tell the owner which PR and why, since merging it changes what main ships.
- **Name the exact store action before acting on an approval.** A bare "approved" or "go ahead" does not say whether it covers a build, a preview APK, or a Play upload. Ask which, then act only on that. Uploads go to a track as a draft unless the owner names another track.
- **Check the build state before saying it is uploaded or ready.** Use `build:list` and quote the status. Answer "no upload yet" until a submit command has actually returned success.
- **Check the Android signing and link file before sending an APK for sign-in testing.** Run `scripts/apk_signing_sha256.py` on the artifact and confirm `assetlinks.json` lists that fingerprint, plus Play's app-signing fingerprint for store builds (references/android-app-links.md).
- **A failure after the password step with an address bar that shows only the scheme (`https`) is a malformed sign-in form action on the identity server, not an app bug.** Reproduce it headlessly and log `requestfailed`; see the keycloak skill's hostname pitfall.
- **A device sign-in return that stays in the browser is a configuration fault until shown otherwise.** Before any new APK, check in this order: the redirect URI the app sends (in the built bundle), the Android link verification file on the web host, the identity server's redirect list, and a headless login that follows the redirect. Read the built APK's manifest and bundle with a zip reader rather than a plain text search, because the manifest is UTF-16.
- **Check the runtime config before calling a build ready for testing.** Cloud builds do not read local `.env` files. Missing `EXPO_PUBLIC_*` values only show on the device. See references/eas-builds.md, "Public runtime config goes in eas.json".
- **A reused internal name in the store listing** is visible to reviewers and to customers, and is hard to undo once the app is public.
- **A plain `scp` of a key file onto a server** replaces that user's whole `authorized_keys` file. Use an append method; see the cybersecurity skill.
- **Rejected or mismatched listing data** is most often caused by a privacy policy that describes features the build does not have, or the reverse. Compare the two before submitting.
- **A draft app in Play Console counts as registered,** but not as published. Do not describe it as live.
- **Testing tracks come before public release.** TestFlight external testing and Play internal testing both need the privacy policy URL but skip the public listing review. Ship to testers that way while public-release items (account deletion, health wording, data forms) are finished.
- **Account deletion is required when the app has accounts.** Both stores reject a build with no in-app way to start deletion. Confirm the control exists in the build before any submission.
- **Confirm the bundle ID in the App Store Connect record before building for iOS.** Read the General Information section of the record, not memory. Apple records can differ from the config by one word (for example `aarvascare` vs `aarvastech`), and the build then cannot be uploaded to that record.
- **Apple access: use an App Store Connect API key with the App Manager role,** saved as a 600-mode key file. The owner creates it. Do not take the owner's Apple ID password, and do not create the app record or invites under the owner's name. If a private key or its contents appear in chat, treat the key as exposed: ask the owner to revoke and reissue it, and never repeat the contents.

## Play Console form answers (from screenshots)
When the owner sends a Play Console screenshot and asks what to answer, reply with the answer only, in short lines, per question. Do not explain the process unless asked.
- **Answer for the build that will be reviewed, not the roadmap.** Tick a sign-in method, a data type, or a health feature only if the reviewer can find it in that build. A planned feature is ticked when it ships, through an update to the form.
- **Account creation.** If the app offers Username and password, Play requires an in-app or web account-deletion URL. Publish that page before submitting. Include a reviewer login only when the reviewer can reach every feature the form claims, and confirm that by signing in before the access box is ticked.
- **Terms of Service URL.** It must be a public HTTPS page with no login, reachable from every country Play lists. The privacy policy and terms are separate documents.
- **Data safety.** Tick the data types the app actually stores (identity, contact, health, activity, photos where face enrolment uses the phone). Leave financial and unrelated personal fields unticked when the app does not collect them.
- **Health apps declaration.** Tick only the health features that exist. Do not tick 'My app does not have any health features' when the app has any.
- **Category and tags.** Play takes one category. Tags are optional. Choose the category that matches the app's primary purpose.
- **Ads and marketing.** Answer 'No' to external marketing when no campaigns run outside the store. Update the answer before the first campaign.

## Publishing legal pages
- Publish a draft legal page only with the review placeholders kept visible, or with the owner's written approval that names each unverified statement and each placeholder being removed. A general "it is fine" does not cover statements the owner has not read: list them and get a clear yes before removing the brackets. Removing the placeholders silently makes unverified claims (for example, governing law or liability limits) look approved.
- Do not fill in an address, postcode or registered entity name from memory. Take it from the published company page or the owner, and say which source you used.

## Output format
- Identifiers table (app, display name, slug, scheme, bundle ID, package, owner decision status)
- Files changed and the grep result for old values
- Check results with exit codes and commit hash
- Store forms still needed from the owner
- Items not verified
