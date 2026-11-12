# Native adday growth RNG raw-sample validation

Date: 2026-11-06

## Finding

The modeled person.adday rare-awakening, breakthrough-history, and automatic-legacy gates converted injected RNG samples with `Number(...)` before validating them. A coercible value such as the string `"0"` could therefore be treated as a valid Unity `Random.value` and trigger a mutation unsupported by the native API contract. In addition, an invalid awakening sample could fall through to later growth RNG gates in the same person callback.

## Change

- Rare awakening, breakthrough-history, the automatic-legacy gate, and the nested legacy-record generator now use the shared native Unity random-sample reader, which requires a finite numeric sample in `[0, 1]` before float32 conversion.
- Invalid results report their stage/reason and raw sample where available.
- `advanceSeason` records invalid awakening and automatic-legacy samples as unresolved outcomes. An invalid awakening does not continue into breakthrough or legacy rolls; invalid breakthrough draws do not continue into automatic legacy creation.
- Invalid samples leave the relevant person, legacy table, and histories unchanged.

## Verification

- Focused growth regression selection: 9 passed, 0 failed; 401 unrelated tests skipped.
- The new test rejects a string sample at the awakening, breakthrough, and legacy gates, including malformed later awakening/breakthrough draws and a malformed legacy-record draw after its trigger passed; it checks that no partial person or history mutation occurs.
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: passed.
- `npm test`: 985 passed, 0 failed, 0 cancelled, 0 skipped.

## Remaining limits

This closes malformed raw-sample handling for these modeled growth branches. It does not establish the native process seed, complete cross-system Unity RNG order, missing seeded/imported growth inputs, original-app replay, or overall gameplay equivalence. Matrix row 3 remains partial.
