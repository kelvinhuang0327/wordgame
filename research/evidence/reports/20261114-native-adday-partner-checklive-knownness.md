# 2026-11-14 native adday partner checklive knownness

## Finding

The hash-pinned `person.adday()` path reaches the event-91/92 branch only when `root.checklive(person.partner)` succeeds, before the tag, job, and level gates. The prototype used boolean-only `nativeCheckLive`, which collapsed an unknown imported lifecycle field into a known miss. That could hide the event branch and misstate whether the shared Unity RNG stream was still known.

## Repair

`advanceNativeAddayPartnerBreakthrough` now uses `nativeCheckLiveWithKnownPrefix`. A known false result still exits without drawing RNG. An unknown field returns the partner ID, field name, and known live-transition prefix, marks random order unknown, and exits before tag mutation or the event roll. `advanceSeason` records that unresolved route and marks the shared adday RNG order unknown when the partner could be a valid candidate.

## Verification and limits

- Focused command: `node --test --test-reporter=spec --test-name-pattern='unknown partner checklive|advanceSeason wires the eligible partner event|event 91 tags|event 92 begins' test/native-adday-partner-breakthrough.test.mjs` — 4 passed, 0 failed, 10 unrelated tests skipped.
- `node --check src/game.mjs` and `node --check test/native-adday-partner-breakthrough.test.mjs` passed.
- The direct regression confirms an unknown partner guest field is reported before source-tag mutation and before the event RNG draw. The seasonal known-path case uses a job value that makes the earlier event-81 gate a known miss.
- An end-to-end seasonal unknown-partner test is not established: the same unknown lifecycle field can stop the earlier `root.ctoday` route before this adday helper is reached. The caller’s unknown-RNG stop therefore remains unverified through a complete season fixture.
- This only repairs knownness for the mapped local partner-breakthrough branch. Full seasonal reachability, Unity RNG parity, original build 1.368 output, and row-13 acceptance remain open; row 13 stays `PARTIAL_MODELED`.
