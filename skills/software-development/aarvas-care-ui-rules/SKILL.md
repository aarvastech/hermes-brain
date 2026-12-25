---
name: aarvas-care-ui-rules
description: Use for AARVAS Care screen design. Applies product UI rules.
---

# AARVAS Care screen rules

Apply these to every screen change in the AARVAS Care web app before asking the owner to test. They are standing rules for this product, not suggestions.

## Layout rules

1. The home-care person page is the reference layout. Facility person pages reuse the same component; do not fork it.
2. A ward with one resident opens straight to that resident's full person page. No ward summary or tile in between.
3. A ward with two or more residents shows one small tile per resident. Each tile shows: name, bed, status pill, activity and fall risk, last check-in, doses taken and missed, checklist items missed, camera on or off. Tapping the tile opens that resident's person page.
4. The ward page shows ward information only: ward name, block, status, occupancy, staff, open alerts count, visits due. No vitals, medicine, food or camera detail on the ward page.
5. Each fact appears once on a page. The same value repeated in the header and in a tile counts as a defect.
6. Tile size: when the owner asks for a smaller tile and more detail together, the two conflict. Build the detail, report the final size, and let the owner choose. A half-width tile cannot carry the full fact list on one row: stack the status pill and the facts in two rows rather than dropping fields.
6a. Multi-step wizards: at 390 px the step indicator must wrap onto a second line or scroll with a visible edge. A horizontal bar that clips its third step reads to the owner as a missing step.

## Data rules

7. A sensor or dispenser event is never shown as taken. Status reads as awaiting staff confirmation until a staff member records the dose with an id and a time.
8. Missing data shows as "—" or an explicit label ("not recorded", "No round logged today"). Never show a normal-looking value for missing data. A dash is acceptable only when the source genuinely has no record; before accepting one, check that the seed writes the record the screen reads, and seed it if it does not.
9. Camera: never in a bathroom or toilet. In a bedroom only with recorded consent. Without consent the card shows "Camera off" and no camera events.
10. Access is per role: manager sees all; nurse and caretaker see allocated wards; doctor and physiotherapist see allocated residents; specialist consultant sees residents who authorised them or are assigned; family sees only their own resident. A facility manager creates and edits staff only inside the facility's own blocks, units and wards; staff set by the rota are read-only there. Creating a staff record never creates a sign-in account.

## Wording rules

11. No screen text may say demo, simulated, simulation, synthetic, sample, test or live, and no country or jurisdiction name. This covers the header, the account display name and the menu, not only page body text: a body-only scan passes while the header still shows a demo label. Keep the source-scan test that enforces this and extend it to the header and nav.
12. Clinical thresholds carry "not yet clinically validated" until a qualified physician signs off.
13. Demo data must read as one real day at the hour the owner views it: times, doses, rounds, checklists, staff on shift and alert statuses all agree. See references/demo-seed-realism.md before editing any seed.
14. The admit form appears only when a bed is free. With no free bed, show "No free bed. Discharge a resident or free a bed first." and hide the form. A form that cannot succeed must not be shown.
15. Pilot and production run the same build and the same profile, and start with no people. Seeded sample residents, staff, alerts or vitals never reach a production host. People enter through the app's onboarding and consent flow.

## Records and onboarding rules

- A count on a stat strip (staff on shift, visits today, beds occupied) includes the configured roster and scheduled records, not only people who have signed in. A zero at the owner's demo hour is a defect.
- Every value on a profile or record shows its source: Provided, Verified (verifier, date, method), Pending verification, or Not recorded. Never show a verified or clinical value without a recorded verifier.
- Registration never implies consent. Consent is a separate record per type, with the person giving it, its scope and its date.
- A family contact does not gain clinical record access. Access follows the consent record and the role.
- No baseline, diagnosis, dose or credential is filled in to make a screen look complete. A medication list is not proof of administration; the administration record is.
- Caregiver observations about dementia are kept apart from clinical assessments and never change a diagnosis or a severity level.

## Navigation and discoverability

- Every new screen must be reachable from the menu in at most two taps. A page linked only from a button on another page is not shipped, even if its URL works. Check it by clicking from the menu, not by typing the URL.
- QA walks start from the menu for each role. A walk that opens routes by URL can pass while the owner cannot find the feature.
- Group menu items into labelled sections (for example Home, Residents, Care, Staff and admin, Reports). A flat list of about ten or more items wraps over several rows on a phone. On a phone, show one menu control that opens the grouped menu.
- Hide an item the role cannot use, and hide the whole group when it becomes empty. Keep the same permission the API enforces.
- Check findability from the menu for every role that owns the feature, before reporting. A page reachable only through a button on another page counts as missing, even when its URL works (the staff hiring form was missed this way).
- One creation path per record type. When a full form replaces a small one, remove the small form from every screen that linked to it, and point those links at the full form.
- A profile's "existing sign-in" link records a link to an account that already exists. It never creates an account, and the picker offers only accounts already in the profile mapping.
- Display names of demo accounts come from the seed data. Change the seed name, not a string in the UI.

## Reporting to the owner

- Lead with the verified result, the count once, and one screenshot path. Skip the process narrative.
- Before naming who holds an assignment or quoting any value (an assistant, a bed, a count), read it from the seed or the record and cite the file. Do not answer from memory; the owner has caught guessed names.
- Ask one decision per message, with the options numbered. Never end a turn with a status-only summary while a job is still running.
- When the owner asks for a screen "asap", send the screenshot first and the detail after.
- Before a production deploy, ask one message with numbered options naming the PR or branch and the parts (API, web or both). "Deploy asap" alone does not name the action; do not guess it.
- Creating a real record on production (a staff member, a resident, an admission) needs a yes that names that record. Run the read-only checks first, and report the created record's name and where to deactivate it.

## Review before asking the owner to test

Run these lenses in order. Report each one with its result. Run targeted tests during the build and the full backend suite once before each deploy, not per commit (see qa-self-validation).

- Development: the suite passes (backend and web), type check clean.
- QA: a browser walk per role at 1280px and 390px. Check sideways overflow as a number, "undefined" text, banned words, and dashes per screen. Use dev-bypass identities only.
- UI/UX: critique, layout and polish with the impeccable skill (installed under creative/impeccable). Its command launcher may need `chmod +x` and an engine download, which needs owner approval first; without it, read the skill's references and review by hand.
  - The UI/UX lens covers menu organisation, not only overflow: count the items per section and per row at 390 px, check the grouping, and check findability (two taps from the menu). An overflow of 0 px and a clean wording scan can still leave a menu that the owner calls unorganised.
  - Do not report the UI/UX lens as passed while an owner screenshot from the same build shows the problem.
- Product: does the screen do what the owner asked, with nothing extra.
- Domain: does the care workflow hold (who sees what, what counts as taken, what an alert means).

A seed row missing for a state the screen must render is a gap. Add it before judging the screen, and report the seed change.

## Setup note

`hermes skills install <name>` stops at a Confirm prompt, which a non-interactive run cannot answer. Pipe the answer: `printf 'y\n' | hermes skills install <name>`. It prints a security scan verdict before the prompt; read the verdict first.
