# Native equipment owner Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed `equip._owner` field is Int32 at offset `+0x38`. The importer and archive projection require an Int32 owner and preserve the supported `-2` sentinel, but `isValidGameSave` previously checked only that a projected owner was an integer at least `-2`. Values above the native maximum passed validation.

## Repair

- Projected `nativeOwner` values now require signed Int32 and must remain at least `-2`.
- The captured `nativeOwnerRaw` source value now requires signed Int32 when present; `null` remains the unknown/malformed-source marker.
- Added a regression for the `-2` sentinel, the Int32 maximum, and positive overflow.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs` declares `_owner` as `int` at `+0x38`.
- `src/native-save-import.mjs` marks an owner known only for signed-Int32 values at least `-2`.
- The importer stores `nativeOwnerRaw` only as a signed-Int32 source value, otherwise `null`.
- `src/native-archive-view.mjs` applies the same signed-Int32 and `-2` constraints before projecting an equipment row.

## Verification and limits

- Before the repair, the focused regression failed because `nativeOwner=0x80000000` passed local save validation.
- Focused projected-owner and captured-source-owner boundary regression: PASS after repair.
- Source/test syntax and scoped diff checks: PASS.
- Original build 1.368 archive reload remains unavailable. Matrix row 15 remains partial.
