# Event 55 xun integration fixture knownness

## Finding

The focused event-55 xun integration regression initially failed before the guest's event-55 expiry was dispatched. The preceding live person reached the earlier event-78 callback with incomplete native relationship state. That callback correctly returned `unknown-source-state` and stopped later adday processing because the shared Unity RNG prefix was no longer known.

The test fixture represented the dense imported roster as native relationship-complete but omitted the corresponding partner, level, enemy, and scalar-knownness values. The fixture now supplies those known values for each imported person. This lets the earlier event-78 gate consume its deterministic miss and reaches the intended event-55 candidate scan without weakening product fail-closed checks.

## Verification

- Event-55 xun integration regression: PASS.
- Combined leave-event and guest-event focused selection across `test/game-event71.test.mjs` and `test/game.test.mjs`: PASS 29/29 selected tests; 498 unrelated cases filtered.
- `node --check test/game.test.mjs`: PASS.
- `git diff --check` for the fixture and matrix: PASS.

The product event-78 and event-55 paths were not changed for this fixture correction. Rows 20 and 21 remain partial: Unity global RNG parity, unsupported roster mutations, and controlled build 1.368 save/replay/rendered output still need evidence. No original app was available for this continuation.
