# Native fallback guest creator RNG validation

Date: 2026-11-06

## Bounded behavior

The `person.adday` fallback route now validates its family `Float Range`, sex sample, appearance/name integer ranges, age `Float Range`, and each optional-equipment gate before those values affect the candidate guest. Nested equipment category, effect, condition, and naming draws use a strict adapter that rejects invalid raw values and range results.

If a malformed draw occurs during equipment creation, the route removes equipment created earlier in the same guest attempt and restores `nextEquipmentId`. It returns `invalid-random-value` with the stage and does not return a guest, mutate source relationships/history, or leave generated equipment. Successful draw order is unchanged.

## Verification

- The new regression failed before the fix: string `"0.5"` at the family draw was coerced and returned `created-guest`.
- Malformed string, null, boolean, negative, and above-one samples are covered across family, sex, age, and equipment-roll stages.
- Integer appearance `Range` failure and malformed nested equipment `Float Range` are covered.
- A late invalid equipment roll after an earlier category generated equipment confirms both equipment records and `nextEquipmentId` are rolled back.
- `node --test --test-reporter=spec test/native-adday-fallback.test.mjs`: 5 passed, 0 failed, 0 skipped, including the `advanceSeason` integration path.
- `node --check src/game.mjs` and `node --check test/native-adday-fallback.test.mjs`: passed.

## Remaining limits

This closes malformed RNG handling for the mapped fallback guest creator slice. Unity global RNG state/call-order parity, fields outside the mapped creator path, other adday routes, and controlled original-app output remain unverified. The full project suite was not rerun.
