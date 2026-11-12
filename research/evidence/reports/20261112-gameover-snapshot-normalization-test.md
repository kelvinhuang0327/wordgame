# Game-over new-game snapshot normalization regression

Date: 2026-11-12 (Asia/Taipei)

## Finding

The game-over new-game flow already preserved the previous browser save and archived a current-schema snapshot. The regression compared that normalized snapshot directly with the raw pre-migration JSON, so constructor and knownness fields added during migration appeared as unexpected data changes.

## Change

- Update the regression to normalize the previous save through `migrateGameSave` before comparing it with the archived snapshot.
- Continue to assert that the prompt advances the snapshot's FIFO sequence by one, the original persisted save string is unchanged, and the prior game remains resumable from the new-game screen.
- No runtime source code changed for this regression correction. Row 1 remains `PARTIAL_MODELED`; original-app screen and interaction parity are still unverified.

## Verification

- Focused game-over snapshot test: passed.
- Full `test/ui.test.mjs`: 131/131 passed, 0 failed, skipped, or cancelled.
- `node --check src/main.mjs` and `node --check test/ui.test.mjs`: passed.

## Source hashes

- `src/main.mjs`: `61d0c7bfd0dfae5e69a7c525e23c1f9a25a144d9426427dfc24aa85f5c7314f3`
- `test/ui.test.mjs`: `bc393021ad3283b695214d5a22d4ac22088d134975f50b0a1f026f8e1d222324`
