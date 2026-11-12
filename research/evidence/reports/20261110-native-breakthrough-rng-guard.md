# Native breakthrough RNG guard

Date: 2026-11-10 (Asia/Taipei)

## Scope

Replica-matrix row 3 (Growth and breakthrough), specifically the `Random.value` gate passed into the xun automatic breakthrough and the `person.lvup` transition.

## Finding

`nativePercentRoll` multiplied `rng()` after float32 coercion. Invalid values such as `null` became `0`; `attemptBreakthrough` compared that result against the success chance, which could select the success branch. `advanceSeason` also treated a malformed automatic gate as a normal failed roll and proceeded through the mutually exclusive per-person suffix.

## Change

- Validate the raw Unity `Random.value` before float32 percentage conversion. An invalid default roll now becomes an explicit unknown value.
- `attemptBreakthrough` rejects non-numeric, non-finite, negative, and greater-than-100 percentage rolls before changing disciple state.
- `advanceSeason` records invalid automatic breakthrough draws in `nativeBreakthroughUnknowns`, preserves the known experience prefix and applicable local maintenance charge, and stops that disciple's success/failure-dependent per-person suffix.

## Verification

- Focused breakthrough checks: name-pattern command exited 0, including invalid direct rolls, automatic xun invalid-roll handling, ordinary successful breakthrough, and the mapped native failure boundary.
- `npm test`: 1029 passed, 0 failed, 0 skipped; 9.96 seconds.
- Current source SHA-256: `src/game.mjs` `f3ebbec742ce2c780303e7e16ccea17528918c410ce3e6ef817a83806ac8c795`.
- Current test SHA-256: `test/game.test.mjs` `8285af3435aa68b5d11e04f59bf314e98942438bf29d1b189e10caf365fcb460`.

## Remaining limits

This prevents malformed injected RNG from choosing a breakthrough result in the prototype. The exact native whole-process RNG state/call-order parity and controlled original-app breakthrough replay remain unverified; row 3 remains partial.
