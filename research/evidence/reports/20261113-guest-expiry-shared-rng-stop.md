# Guest expiry unresolved follow-up: shared RNG stop

Date: 2026-11-13

## Scope

This change covers the `advanceSeason` handoff after mapped guest-expiry handlers for events 55, 56, 57, 58, 60, 61, 62, 65, and 67 return either `effects-applied-schedule-unknown` or `known-prefix-applied-schedule-unknown`.

Those statuses mean the expiry handler preserved its known effects, but its re-entry into `root.guestevent` did not establish the complete next schedule. Continuing later people with the same injected RNG provider would claim a process-wide Unity RNG continuation that the current model cannot establish.

## Change

`src/game.mjs` now records a `nativeAddayRngOrderStop` at `guest-event-{eventNum}-expiry-followup`. It retains the expiry result and its known effects, exposes the unresolved follow-up status, and skips later non-pet roster entries. When the follow-up does not report an exact draw count, the stop record now stores `consumedDraws: null` instead of implying zero. It does not fabricate a selector, delay, or subsequent event.

This is a conservative prototype boundary. It does not establish the original app's complete RNG state, exact draw count, or runtime output.

## Focused verification

- `node --test --test-name-pattern='event 57 expiry|event 65 preserves an invalid guest follow-up gate' test/game.test.mjs test/native-event65-expiry.test.mjs` — PASS 4 selected tests, 0 failures. The regressions cover an event-57 unknown enemy-list follow-up and an event-65 known-prefix expiry with an invalid follow-up RNG value; both assert later roster entries are skipped. The event-65 case also checks that the unreported exact draw count remains null.
- `node --check src/game.mjs test/game.test.mjs test/native-event65-expiry.test.mjs` — PASS.
- `git diff --check` — PASS.

The 27-row replica matrix receives this scoped note on rows 21–25 and 27. The common handoff is covered by the two integration examples above; each expiry event's independent native branch is not thereby revalidated. No full suite or controlled build 1.368 replay was run.
