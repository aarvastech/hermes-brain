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
6. Tile size: when the owner asks for a smaller tile and more detail together, the two conflict. Build the detail, report the final size, and let the owner choose.

## Data rules

7. A sensor or dispenser event is never shown as taken. Status reads as awaiting staff confirmation until a staff member records the dose with an id and a time.
8. Missing data shows as "—" or an explicit label ("not recorded", "No round logged today"). Never show a normal-looking value for missing data.
9. Camera: never in a bathroom or toilet. In a bedroom only with recorded consent. Without consent the card shows "Camera off" and no camera events.
10. Access is per role: manager sees all; nurse and caretaker see allocated wards; doctor and physiotherapist see allocated residents; specialist consultant sees residents who authorised them or are assigned; family sees only their own resident.

## Wording rules

11. No screen text may say demo, simulated, simulation, synthetic, sample, test or live, and no country or jurisdiction name. Keep the source-scan test that enforces this.
12. Clinical thresholds carry "not yet clinically validated" until a qualified physician signs off.

## Review before asking the owner to test

Run these lenses in order. Report each one with its result.

- Development: the suite passes (backend and web), type check clean.
- QA: a browser walk per role at 1280px and 390px. Check sideways overflow as a number, "undefined" text, banned words, and dashes per screen. Use dev-bypass identities only.
- UI/UX: critique, layout and polish with the impeccable skill (installed under creative/impeccable). Its command launcher may need `chmod +x` and an engine download, which needs owner approval first; without it, read the skill's references and review by hand.
- Product: does the screen do what the owner asked, with nothing extra.
- Domain: does the care workflow hold (who sees what, what counts as taken, what an alert means).

A seed row missing for a state the screen must render is a gap. Add it before judging the screen, and report the seed change.

## Setup note

`hermes skills install <name>` stops at a Confirm prompt, which a non-interactive run cannot answer. Pipe the answer: `printf 'y\n' | hermes skills install <name>`. It prints a security scan verdict before the prompt; read the verdict first.
