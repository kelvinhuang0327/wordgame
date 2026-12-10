# Native legacy and pet ID import boundaries

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `person._legacy` (+0xD0) and `person._pet` (+0xDC) as `Int32`. The importer used `Number.isInteger` without a signed-width check. An overflowing value could therefore be marked known and then fail local save validation; `_legacy` values below its `-1` no-record sentinel could also be projected as known.

## Repair

- `_legacy` is preserved only for `-1..0x7fffffff`; invalid values project to `-1` with `nativeLegacyIdKnown=false`.
- `_pet` is preserved only when it fits signed Int32; out-of-range values use the safe local fallback with `nativePetIdKnown=false`. Valid in-range values retain their exact value.
- The original decoded source row remains untouched.

## Verification and limits

- Focused regression covers legacy sentinel, overflow, invalid negative sentinel and fractional values; pet signed-boundary, overflow and fractional values; local save validity; and source immutability.
- `node --test --test-reporter=spec --test-name-pattern='legacy and pet links|missing legacy ID|native _pet ID link' test/native-save-import.test.mjs`: PASS, 3 selected tests; 79 unrelated tests skipped by the name filter.
- Type evidence: `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `_legacy` and `_pet` as `int`; `isValidGameSave` already enforces the signed boundary for these projections.
- This repairs local import knownness only. Controlled build 1.368 `.sa` load/re-save and runtime behavior remain unverified; matrix rows 11 and 15 remain partial.
