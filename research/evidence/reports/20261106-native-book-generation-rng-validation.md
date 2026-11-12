# Native book generation RNG input validation

Date: 2026-11-06

## Change

`generateNativeBookRecord` now uses the shared native Unity RNG readers for its `Random.value` gates and effect-index `Random.Range` call. Raw samples must be numeric finite values in `[0,1]`; `Float Range` results must be numeric, finite, and inside the requested bounds. Malformed strings, nulls, booleans, non-finite values, and out-of-range values return the existing `unknown-rng-result` path instead of being coerced or clamped into a plausible book.

The recovered call order, rerolls for zero effect-base slots, and float32 calculations are unchanged. This does not reconstruct the Unity process seed or whole-game draw position.

## Verification

Command:

```sh
node --test --test-name-pattern='native book generation|native book effect selection' test/game.test.mjs
```

Result: 3 passed, 0 failed, 400 unrelated tests skipped. The new focused case checks invalid raw values at the first c1 gate, invalid provider output from the native float-range call, invalid fallback samples used for that range, and an invalid final effect-value sample. `node --check src/game.mjs` and `node --check test/game.test.mjs` also passed.

The test run is recorded for this focused change only. The full suite and controlled original-app book-generation replay were not run.

## Remaining limits

The matrix row remains partial: complete `root.creatbook` RNG stream/state parity, generated output comparison against a controlled original-app run, and other book-writer input gaps are unresolved.
