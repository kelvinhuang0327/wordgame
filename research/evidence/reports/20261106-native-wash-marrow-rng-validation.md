# Native wash-marrow Unity Range validation

Date: 2026-11-06

## Finding

The grade-7 wash-marrow path used `Number(rng())` and computed a slot from that value directly. This bypassed an injected Unity `Random.Range(0, 4.99)` implementation, coerced malformed raw samples such as strings, and used a different interpolation from the recovered Unity float Range operation.

## Change

- Grade-7 root selection now calls the shared strict float-Range reader with bounds `0` and `4.99`.
- When the RNG provider exposes `rangeFloat`, the native Range operation is used and its result must be a finite number within bounds. Value-only providers use the recovered float32 Unity interpolation and reject malformed raw samples before conversion.
- Missing, throwing, malformed, or out-of-range RNG results leave the target's roots, scalar grade, and pill inventory unchanged.
- The existing `r=0.6` expectation now reflects the recovered `min*r + max*(1-r)` interpolation: the result is about `1.996`, which truncates to root index 1.

## Verification

- `node --test --test-reporter=spec --test-name-pattern='native marrow washing' test/game.test.mjs`: 6 passed, 0 failed, 399 skipped.
- Coverage includes use of the supplied `rangeFloat` provider, malformed raw samples (`"0.5"`, `null`, boolean, below zero, and above one), invalid Range outputs, and a throwing Range provider; failure cases compare the whole game state to its pre-call snapshot.
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: passed.
- `research/evidence/native-wash-marrow-analysis.json` pins the native float Range call and `[0, 4.99]` bounds.

## Remaining limits

This fixes the grade-7 wash-marrow Range boundary and its malformed-input behavior. Exact Unity startup state and cross-system RNG call order, original-app save/runtime acceptance, seeded roster linggen data, and whole-game parity remain unverified. The full project test suite was not rerun.
