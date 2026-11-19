# Projected native attack Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed `person` schema declares `_atk` and `atkmax` as Int32 fields. Native import projects them to local `attack` and `maxAttack`, but `isValidGameSave` previously accepted any finite number for both. Out-of-range and fractional values could therefore pass local save validation.

## Repair

- The local `attack` projection now requires signed Int32.
- The local `maxAttack` projection now requires nonnegative signed Int32, while retaining the explicit pre-cday zero state.
- Added regressions for Int32 endpoints, overflow, and fractional values.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `_atk` and `atkmax` as `int`.
- `src/native-save-import.mjs` maps `_atk` to `attack` and `atkmax` to `maxAttack`; malformed values are rejected at the import boundary.
- The pre-cday constructor-zero state is separately marked and requires both values to be zero.

## Verification and limits

- Before the repair, the focused regression failed because `attack=0x80000000` passed save validation.
- Focused attack-boundary regression: PASS after repair.
- Source/test syntax and scoped diff checks: PASS.
- Original build 1.368 save import/reload remains unavailable. Matrix row 15 remains partial.
