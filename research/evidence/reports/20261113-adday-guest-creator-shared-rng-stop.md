# B20144 guest creator invalid RNG: shared stream boundary

Date: 2026-11-13

## Finding

The integrated `advanceSeason` path creates the event-567 guest through the
native `person.adday` route at B20144. When a required creator sample is
invalid, no guest is appended, but later same-xun relationship callbacks
would otherwise consume the same RNG provider and imply a continuation that
the local model cannot establish.

## Change

`src/game.mjs` now records `nativeAddayRngOrderStop` at
`B20144-adday-guest-creator` when `createNativeAddayGuest` returns
`unknown-rng`. The existing roster guard skips later non-pet entries. Known
effects before the invalid sample are retained; no guest or downstream
relationship result is invented.

The regression fixture explicitly marks native relationship inputs and
`nativeLevelL` as known, so the scripted invalid sample reaches B20144 instead
of stopping earlier at event 78. The invalid sample is the tenth raw
`Random.value`; the route reports 28 total creator RNG calls including
integer/float `Range` calls. Later roster entries do not consume more raw
samples.

## Focused verification

- `node --test --test-reporter=spec --test-name-pattern='native person.adday event-567 guest and B14344 creator paths stay independently mapped|native adday guest creator fails closed on invalid RNG and stops its later xun callbacks' test/game.test.mjs` — PASS, 2 selected tests, 0 failures. The integration test confirms the normal guest/creator routes; the invalid-RNG test checks no guest insertion, no later raw RNG samples, the stop record, and skipped later roster entries.
- `node --check src/game.mjs test/game.test.mjs` — PASS.
- `git diff --check` — PASS.

This closes only the local invalid-RNG continuation defect for this creator
route. It does not establish full B20144 branch parity, Unity RNG state or
controlled build 1.368 output. The person-creation matrix row remains
`PARTIAL_MODELED`.
