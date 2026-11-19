# Native cday missing-job guard reachability review

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned build 1.368.4 `root.ctoday` path uses the person's native `_job`: values below 1 enter the `dns.lv_money[_level_l]` fee path; values at least 1 clear `nomoney` and skip payment. A missing `_job` does not establish either branch.

The cday helper already returns `unknown-native-job` when both the mutable `nativeJob` projection and the imported row's `_job` are absent. The UI helper can infer a role from `job`, but a saved game cannot reach that state through normal loading: `isValidGameSave` requires an integer `nativeJob`, and the native-import handler rejects an import that fails that validator. When `nativeJob` is numeric, it is the current mutable job state and must continue to outrank the immutable imported-row snapshot after an assignment.

## Decision

No code change was made. The candidate UI discrepancy exists only for a missing projected `nativeJob`, which current save validation and the normal import gate reject. The `job: "cultivate"` fallback remains appropriate for non-imported prototype state, while numeric `nativeJob` continues to represent the current job after user assignment.

## Evidence

- `research/evidence/native-ctoday-money-maintenance-analysis.json` pins the `_job` branch, `dns.lv_money` table, and strict balance comparison.
- `src/native-save-import.mjs` copies the source row into `nativeImportedRecord` and initially projects `source._job` into `nativeJob`.
- `src/game.mjs` `isValidGameSave` requires an integer `nativeJob`; the native-import handler validates the imported game before persistence.

## Verification and limits

- `isValidGameSave` requires an integer `nativeJob`; the attempted UI fixture without it did not load an assignment row. With a valid numeric `nativeJob=0`, the UI showed the projected current 0.1 fee even when the preserved raw row omitted `_job`.
- Existing focused cday game tests for missing `_job`, exact fee/equality behavior, and guest payment: PASS (3 selected).
- Existing assignment-panel price tests for known and missing native level: PASS (1 selected).
- `python3 -B scripts/analyze_native_ctoday_money_maintenance.py`: PASS; build hashes, source fee values, and native comparison gates match the pinned analysis.
- Source syntax and scoped diff checks: PASS.
- Original-app fee behavior and save/reload remain unverified. Matrix row 10 remains partial.
