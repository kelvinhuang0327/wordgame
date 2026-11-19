# Native person feel and dan Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed `person` class declares `_feel` (`+0x138`) and `_dan` (`+0x130`) as signed Int32. Import rejects malformed values, and local event/effect code stores these scalars as integers, but `isValidGameSave` previously required only finite JavaScript numbers. Fractional and out-of-range values could pass local save validation.

## Repair

- `isValidGameSave` now requires both `feel` and `dan` to be signed Int32.
- Added endpoint and overflow regressions for both fields.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `_dan` and `_feel` as `int` at offsets `+0x130` and `+0x138`.
- `src/native-save-import.mjs` validates these source scalars as Int32 before projecting them to local `dan` and `feel`.
- Native setters and modeled updates store integer values.

## Verification and limits

- Before the repair, the focused regression failed because an overflowing `feel` value passed `isValidGameSave`.
- Focused signed-Int32 scalar-boundary regression: PASS after repair.
- Source/test syntax and scoped diff checks: PASS.
- Original build 1.368 import/reload remains unavailable. Matrix row 15 remains partial.
