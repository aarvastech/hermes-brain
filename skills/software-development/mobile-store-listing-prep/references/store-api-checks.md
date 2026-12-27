# Read-only store checks (App Store Connect and Google Play)

Use these before any build upload, to confirm the store record matches the app config. Both checks are read-only, or open and immediately delete a draft with nothing published.

## Secret files
- Keep the App Store Connect `.p8` key, the Key ID and the Issuer ID in the agent's private secrets folder, mode 600. Keep the Key ID and Issuer ID in an env file next to the key.
- Keep the Google Play service account JSON in the same folder, mode 600.
- Never store them in the repo, in GitHub, or in chat. Check the file's mode and that it parses, but never print its contents.
- The Key ID is in the key's file name. It is not a bundle ID. Keep them separate.

## App Store Connect (iOS)
1. Build a JWT with ES256: header `kid` = Key ID; claims `iss` = Issuer ID, `aud` = `appstoreconnect-v1`, `exp` within 20 minutes.
2. GET `https://api.appstoreconnect.apple.com/v1/apps?limit=5` with `Authorization: Bearer <jwt>`.
3. Compare each returned `bundleId` with the value in app config. A mismatch means a new App ID and app record are needed, because Apple cannot rename a bundle ID.

## Google Play (Android)
1. Load the service account with scope `https://www.googleapis.com/auth/androidpublisher` (google-auth, plus the `requests` package in the same venv).
2. POST `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/<package>/edits` with `{}` to open a draft edit. Then DELETE `.../edits/<id>`. This proves the account has release access without publishing anything.
3. A 403 means the service account has not been invited in Play Console with access to the app. The owner grants that in Play Console, under Users and permissions.

## Pitfalls
- Check the bundle ID or package in the store record before writing it into `app.json`. The store record is the one that matters after the first upload.
- Run the check from the repo's own venv. A system Python without the package fails with a misleading import error.
- A heredoc script can trip the approval gate. It is still safe, since it only reads the key.
