# Preserve constructor-zero combat state on native import

## Finding

The native importer previously converted `atkmax = 0` to a local cap of 1 even when `_atk` was also zero. The existing native person model treats the exact `attack = 0` / `maxAttack = 0` pair as the pre-first-`cday` constructor state, and the first completed `cday` computes the cap. Import now preserves this pair and marks `nativeCombatStatsInitialized = false`, so the established cday path remains responsible for initialization. Since the mapped `getatkmax` formula clamps initialized caps to at least 1, import also rejects negative `atkmax` and zero cap paired with nonzero `_atk` rather than coercing either into a different combat state.

## Evidence and verification

- The existing constructor-state invariant and first-cday transition are documented in `research/evidence/reports/20261105-current-tree-regression.md` and `research/evidence/person-growth-analysis.json`.
- `test/native-save-import.test.mjs` passes 107/107, including regressions for the exact pre-cday pair and rejection of negative or inconsistent caps.
- `test/game.test.mjs` passes 542/542, including the first-cday cap initialization path.
- Source syntax checks and scoped `git diff --check` pass.

This preserves the known local constructor state for the exact double-zero pair. It does not prove build 1.368 import/reload acceptance or all native helper effects for every creator route.
