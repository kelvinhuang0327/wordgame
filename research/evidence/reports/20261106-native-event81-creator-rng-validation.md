# Native event-81 generated guest RNG validation

Date: 2026-11-06

## Bounded behavior

The event-81 generated-guest creator now uses the strict native Unity RNG adapter for raw `Random.value`, integer `Range`, and float `Range` draws. Invalid values return an `unknown-event81-rng` result with the failing stage instead of being coerced into a plausible sample or escaping as a range exception.

The creator does not append the generated person, consume its person ID, or enqueue the event-34 prompt after a creator RNG failure. If nested equipment generation fails after earlier equipment was created, the attempt removes that equipment and restores `nextEquipmentId`. Event-81 cleanup performed before entering the creator remains applied, matching the existing caller prefix.

## Verification

- The malformed-creator regression failed before the fix: string `"0.5"` at the family draw was coerced and returned `generated-guest-event34-pending` instead of an unknown-RNG result.
- The regression covers invalid raw samples at family, level, age, and equipment-roll stages; an invalid appearance integer `Range`; malformed nested equipment float `Range`; and rollback when a later equipment roll fails after an earlier item was created.
- `node --test --test-reporter=spec test/native-event81-producer.test.mjs`: 12 passed, 0 failed, 0 skipped, including generated-guest field and `advanceSeason` integration cases.
- Related bounded regressions: `test/native-adday-fallback.test.mjs` 5 passed and `test/game-event71.test.mjs` 21 passed.
- `node --check src/game.mjs` and syntax checks for all three focused test files passed.

## Remaining limits

This closes malformed RNG handling for the mapped event-81 generated-guest creator and its nested equipment rollback. Unity global RNG state and full call-order parity, complete `root.creatperson` field/persistence parity, the exact original-app event-81 interaction, and whole auto-recruitment equivalence remain unverified. The full project suite was not rerun.
