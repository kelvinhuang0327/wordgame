# Event 60 `enemy0` input knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned event-60 expiry handler first gates on native `enemy0 == -1`;
only then does it append tag 15, write the sect event, change family, and
continue job cleanup and guest scheduling. The local importer tracks whether
`enemy0` is actually known with `nativeEnemy0Known`. A numeric placeholder such
as `-1` is not evidence of the native gate when that marker is explicitly
false.

Before the repair, event 60 checked only `Number.isInteger(person.enemy0)` and
treated an unknown `-1` placeholder as a passing gate. A regression reproduced
this: the expected unresolved result was absent, and the path proceeded into
known effects.

## Repair

`advanceNativeGuestEvent60Expiry()` now uses the existing
`hasKnownNativeEnemy0()` accessor before comparing against `-1`. Unknown
enemy0 state stops before tag, history, family, job, or follow-up effects. The
known `-1` route and known non-`-1` early return retain their existing behavior.

## Evidence and verification

- `npm run analyze:guest-event60-expiry` passes against the pinned event-60
  expiry analysis.
- The new regression was observed failing before the source change and passes
  afterward.
- Event-60 focused game tests pass **7/7**.
- Combined affected event-55/56/58/60, guest-expiry, leave-event, recruitment,
  and adday regression tests pass **611/611**.
- `node --check` for the changed source and test, plus scoped
  `git diff --check`, pass.
- No controlled build-1.368 runtime replay was performed.

## Remaining scope

This prevents a local unknown relationship placeholder from being treated as a
known native gate. It does not prove Unity RNG state, enemy-list parity,
controlled original-app expiry output, or chronicle layout/click behavior.
Matrix row 25 remains `PARTIAL_MODELED`.
