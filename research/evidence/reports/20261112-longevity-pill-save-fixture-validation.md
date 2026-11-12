# Longevity-pill save fixture validation

Date: 2026-11-12 (Asia/Taipei)

## Finding

The nonreciprocal-partner event-93/147 regression configured `nativeRelationshipsKnown: true` but omitted the required knownness markers for `par0` and `enemy0`. The fixture was already invalid before `useLongevityPill`; `isValidGameSave` correctly rejected it. The emitted personal and sect event records each passed their record-shape validation.

## Change

The fixture now sets `nativePar0Known` and `nativeEnemy0Known` to `true` together with its complete relationship snapshot. The save validator and product behavior remain unchanged.

## Verification

- Exact focused game case: 1 passed, 0 failed, 455 unrelated cases skipped.
- The case validates event 93/147 payloads, save validity, save/reload, and persisted event-147 input payload.
- Full suite and controlled original-app comparison were not run.

## Remaining scope

This repairs a test-fixture validity error only. Longevity-pill runtime/RNG parity and controlled original-app behavior remain unverified; replica-matrix row 9 remains `PARTIAL_MODELED`.
