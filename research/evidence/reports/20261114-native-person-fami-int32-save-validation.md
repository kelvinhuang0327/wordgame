# Native person family code Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed `person._fami` field is signed Int32 at offset `+0x94`, and native import projects it to `person.fami`. The save validator enforced Int32 only when `nativeFamiKnown` was true; an unmarked local projection could contain either signed overflow and still pass validation.

## Repair

- Every non-null projected `fami` now requires signed Int32, independent of its provenance marker.
- A true `nativeFamiKnown` marker still requires a concrete Int32 value.
- Added boundary and overflow regressions with the knownness marker absent.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `_fami` as `int` at `+0x94`.
- `src/native-save-import.mjs` projects the source field directly as `fami` and tracks whether it was known.

## Verification and limits

- Before the repair, the focused regression failed because `fami=0x80000000` passed when the marker was absent.
- Focused family-code boundary regression: PASS after repair.
- Source/test syntax and scoped diff checks: PASS.
- Original build 1.368 import/reload remains unavailable. Matrix row 15 remains partial.
