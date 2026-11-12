# Native event-71 child RNG validation

Date: 2026-11-06

## Finding

`advanceNativeLeaveEvent` event 71 and `createNativeEvent71Child` consumed the child-sex, inherited-tag, and child-tag `Random.value` samples through `Number(rng())`. Coercible invalid values could therefore become plausible Unity samples. The final child-tag sample was also read after the source's `partner0` had already been cleared.

## Change

- These three draw stages now use the shared strict native RNG reader, which rejects non-number and out-of-range samples before float32 conversion.
- Event-71 appearance and name integer-Range failures now return `unknown-rng` with a stage instead of escaping as an exception.
- The child-tag sample is validated before mutating the source relationship, queuing the child's face vector, changing live state, appending the child, or enqueueing the prompt.
- Invalid child RNG input leaves no child, consumed ID, source relationship change, or prompt. The already-expired event timer remains at zero and marked changed.
- Successful draw order and callback behavior are unchanged.

## Verification

- The new malformed-sample regression failed before the fix: string `"0.5"` was coerced and produced `event71-choice-pending` instead of stopping.
- Focused event-71 selection: 3 passed, 0 failed, 18 skipped.
- `node --test --test-reporter=spec test/game-event71.test.mjs`: 21 passed, 0 failed, 0 skipped.
- `node --check src/game.mjs` and `node --check test/game-event71.test.mjs`: passed.

## Remaining limits

This closes malformed RNG handling for the event-71 child-sex, inherited-tag, child-tag, and face/name integer-Range boundaries. Unity RNG state and full `root.creatperson` field parity, original-app event-71 interaction, history presentation, and overall leave-event equivalence remain unverified. The full project suite was not rerun.
