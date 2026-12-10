# Unknown native age in recruitment history callbacks

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned event-51 callback history schema supplies the new person's `_age` as a personal event-51 payload field. In the prototype, acceptance of event 51 and event 164 also records a payload containing `person.age`. An imported numeric placeholder marked `nativeAgeKnown=false` could therefore be written as if it were a measured age.

## Change

- Accepting event 51 or event 164 now returns `event-person-age-unknown` before removing the queued prompt or mutating either person when the new person's native age is unresolved.
- Decline paths remain available where their mapped payload does not use the person's age.
- The UI explains that the callback remains pending until the age source is resolved.

## Verification

- `test/native-autorecruitment.test.mjs`: 4 passed, 17 skipped by name filter. Coverage includes both existing valid acceptance paths and both unknown-age no-mutation cases.
- `test/ui.test.mjs`: 1 passed, 133 skipped by name filter. The UI test confirms the warning and that the queue, person state, and history remain unchanged.
- JavaScript syntax checks and `git diff --check` passed.

## Evidence and limits

The event-51 age field and callback writer are recorded in `research/evidence/native-event51-personal-history-analysis.json`. Event-164 callback history remains part of a partial local model; this guard prevents local placeholder data from being exported as certain. Controlled build 1.368 behavior for malformed or incomplete age data remains unverified. Rows 6 and 19 remain `PARTIAL_MODELED`.
