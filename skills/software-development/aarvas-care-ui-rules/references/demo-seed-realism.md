# Demo seed realism checklist

Use before editing any demo profile or seed row, and before judging a facility screen as "realistic".

## Clock
- Pin the demo clock for every browser walk over a time-dependent screen (set the demo-clock variable to the hour the screen should show). A walk at night shows empty states: no dose due, no round logged, zero steps. Those pass the checks and say nothing about the daytime screen.
- Walk at a daytime hour and read the screenshot. Backend tests at fixed times do not replace the walk.
- Rounds and records seeded at API start are written only for times that are already past on the pinned clock. A clock set before a resident's first round leaves that tile with no check-in: pin the clock after the first round, or seed the round for an earlier time.
- A fixed clock is for the walk only. Remove it before handing the environment back, so the next session starts on real time.

## Times
- Every event on one resident's day is in order: activity and steps accumulate through the day, rounds and checklists fall between them.
- "Last activity" shown on a tile is not later than the last check-in shown on the same tile.
- No alert is earlier than the event it reports. A fall alert needs a fall in the timeline at that time.

## Medicines
- A dose before its scheduled time shows as upcoming, not due.
- Taken needs a staff record with an id and a time. A dispenser or sensor event alone is "awaiting staff confirmation".
- Most doses are on time; at most one or two missed per resident per day, each with a reason or follow-up. No "0 of N" mid-day.

## Status and alerts
- Watch or Critical needs at least one open alert behind it. ALL OK cannot sit beside an open critical alert.
- Status pill, alert count and timeline agree on the same page.

## Names and staff
- One name per person across tiles, person page, care team and rota.
- Each nursing assistant is assigned to the resident they serve. Show the role next to any name that lacks one.
- "Staff on shift" counts come from the configured rota at the demo hour, not only from accounts that have signed in.

## Visits and rounds
- Today's visits include past ones (completed) and later ones (scheduled), so the counts are not 0/0.
- Each resident with a tile has at least one round before the demo hour and a checklist with a real missed count.

## Coverage
Before a walk, check the seed has a row for each state the screen renders: one resident, two residents on a ward, no round logged, consent given and not given, a missed dose, an empty bed. A missing state is a seed gap to fix first, and it goes in the report as a seed change.