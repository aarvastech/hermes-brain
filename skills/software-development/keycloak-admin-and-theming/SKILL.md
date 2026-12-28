---
name: keycloak-admin-and-theming
description: Use when administering Keycloak users, realms or themes.
---

# Keycloak admin and login theming

## Procedure: admin commands

1. Log in from inside the container, using the container's own environment variables so no password appears in the command line or the logs. Run the login and every `kcadm.sh` command in the same `docker exec` call. A later call in a fresh exec fails with "Session has expired" because the login is not kept between calls:
   `docker exec <kc-container> sh -c '/opt/keycloak/bin/kcadm.sh config credentials --server http://localhost:8080 --realm master --user "$KEYCLOAK_ADMIN" --password "$KEYCLOAK_ADMIN_PASSWORD" && /opt/keycloak/bin/kcadm.sh get clients -r <realm> --fields clientId,redirectUris'`
   Find the container's name with `docker ps`. Do not guess it.
2. Create users with `create users -r <realm> -s username=<u> -s enabled=true -s emailVerified=true -s email=<e> -s firstName=<f> -s lastName=<l> -s 'attributes.<name>=["<value>"]'`. Create accounts without passwords. The owner sets each password with the owner's own script or `set-password`; never set or print one in chat.
3. Assign the app's realm roles with `add-roles -r <realm> --uusername <u> --rolename <role>`, then read them back with `get-roles -r <realm> --uusername <u>`. The account must list the app role, not only `default-roles-<realm>`. Before assigning a role, grep the code that reads realm roles (for example a `has_role` helper or a role map in another app on the same server) to confirm the role grants nothing it should not. Assign only roles the app's role map names, and only after the owner has approved the change, because it alters token claims for live accounts.
4. Verify with `get users -r <realm> -q username=<u> --fields username,enabled,requiredActions`. An empty `requiredActions` list is expected for a password-less account.
4. Change realm settings with `update realms/<realm> -s <key>=<value>`, and read the setting back.
5. Create a realm role with `create roles -r <realm> -s name=<role> -s 'description=<text>'`. A new role grants nothing until an account is assigned it. To check that an account has a password without reading it, run `get users/<id>/credentials -r <realm>` and read only the `type` field.

## Procedure: login theme change

1. Keep the current theme name. Put the new theme in place, then run the file-permission and template checks below.
2. Set `loginTheme` on the realm only after the theme files are present in the container.
3. Restart Keycloak only when no sign-in is in progress, and tell the owner that sessions will end.
4. Render the sign-in page in a browser (Playwright), at phone and desktop widths. Check the title, the logo, the button, and the card's bounding box. Do not decide from the HTTP status.
5. Check `docker logs <kc-container>` for `TemplateNotFoundException` and `ERROR` lines. Any hit means the page is broken even if the status is 200 or 500 on the first request.
6. If anything fails, set `loginTheme` back to the previous theme name at once, then re-test.

## Procedure: client redirect URIs for an app

1. List the clients first, with `get clients -r <realm> --fields clientId,redirectUris,publicClient`. A realm may already hold a mobile client for the app's scheme. Reuse it instead of creating another.
2. Each platform's app returns to its own scheme. The web client's list does not cover a mobile scheme, so a mobile sign-in fails with `invalid_redirect_uri` even when the web sign-in works.
3. To add a URI, get the client ID, then `update clients/<id> -r <realm> -s 'redirectUris=[...]'` with every existing entry plus the new one. Read the list back. Replacing the list drops the existing entries.
4. Check the endpoint without signing in: an authorization request with the new URI should redirect to the app scheme, and the old URI should return an error.

## Pitfalls

- A FreeMarker import of a template path that does not exist returns HTTP 500 on the sign-in page for every user. The container log shows `TemplateNotFoundException`. Remove the bad import, then re-test the page. Inherit the stock look with `parent=keycloak` in `theme.properties` and do not import `common/keycloak.ftl` unless the server's theme folder is confirmed to contain it; a copied import path from another Keycloak version is the usual cause.
- Copy theme files in as root (`docker exec -u 0` for `mkdir` or `mv`, then `chmod -R a+rX`). The Keycloak user cannot create folders in the theme root, and the failure is a permission error that looks like a missing file.
- Keycloak caches theme stylesheets. An edit to an existing CSS file can keep serving the old copy after a restart. Put new rules in a newly named file, list it in `theme.properties` under `styles=`, and confirm the browser loads that file.
- Judge a layout change from measurements, not from the page status. Check the card's left and right margins and the page's horizontal overflow at 390 px and 1280 px.
- The token issuer must equal the public address that clients use (the `--hostname` setting). The API can fetch the signing keys over an internal URL; it does not need the public one.
- The app's header label reads the first realm role in the token. An account that holds only `default-roles-<realm>` shows that name on screen. Give every role the app uses a label in the UI's role map (for example `caregiver` → Caretaker, `doctor` → Doctor), or the raw role name appears instead.
- Keep admin credentials and the QA account list out of the repo and out of chat. Record only account names and roles.
- A realm role alone does not give an account screens in an app that takes access from a profile record (for example a staff or member entry in the seed profile). Create the matching profile record as well, or the account signs in and sees an empty or no-access screen. Check the profile's sign-in name mapping for each new username before the browser check.
