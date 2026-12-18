# Live verification recipes (AARVAS Care)

Read-only checks run first. Any write on the live site needs the owner's yes that names the record (see SKILL.md).

## Sign-in with the role accounts
- Credentials come from `~/.hermes/secrets/facility-passwords.env` (keys such as FAC_MANAGER_USER / FAC_MANAGER_PW). Load them in the script; never print them.
- Flow: open the site root `/app`, wait for `#username`, fill it, click `#kc-login` or `input[type=submit]`, then wait until the URL no longer contains `auth.network`, then `networkidle`.
- Run with `~/work/qa-venv/bin/python`. A foreground command is capped at 600 s; start longer runs with background=true and notify=true.

## Filling a React form (controlled inputs)
- Setting `el.value` alone does not update React state. Use the native setter and dispatch events:
  `Object.getOwnPropertyDescriptor(el.constructor.prototype, 'value').set.call(el, v)`, then dispatch `input` and `change` with `bubbles: true`.
- Selects: find the option by its visible text, set `selectedIndex`, dispatch `change`.
- Checkboxes: click the input only when `checked` is false.
- Locate the form by its submit button: walk up from the button until the ancestor contains the text input, a select and a checkbox. Playwright role or label selectors often miss inputs that have no label element.
- Inspect before filling: list each visible input, select (with options) and button (with text) once, then write the fill code from that list.

## Reading the page's own API
- The app's bearer token is not exposed to page JavaScript. Capture the `Authorization` or `X-Dev-Authorization` header from the page's own `/api/` requests with `page.on("request")`, then reuse it through `page.request.get/patch` with that header.
- Confirm the header was captured before calling anything (a capture that never fires looks like an empty list).

## Writes on live (only after the owner's named yes)
- Create through the real form so the path is exercised; then read the list back through the API and confirm the row.
- Deactivate through the API with the approved record's id (for example a PATCH with `active: false`), then read the list back and confirm the flag.
- Report the record's name and id, and where to deactivate it.

## Phone and desktop checks
- Viewports: 390 px wide for phones, 1280 px for desktop. Record `document.documentElement.scrollWidth - clientWidth` as the overflow number per page.
- Menu checks: open the grouped menu from its single control at 390 px; count the items per section; confirm each target page loads.
