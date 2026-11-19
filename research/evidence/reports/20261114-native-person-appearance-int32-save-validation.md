# Native person appearance Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The build 1.368 `persons_face` record contains an `Int32[22]` appearance vector. Import and face-save queue paths checked signed-Int32 elements, but `isValidGameSave` only checked that the 22 values were integers. An overflow value therefore passed validation for a local save.

## Repair

- `isValidGameSave` now requires each appearance-vector entry to be signed Int32.
- Added regressions for both signed endpoints and both overflow directions.

## Evidence

- `research/evidence/native-person-face-generation-disassembly.txt` maps `dns.randomface` to an `Int32[22]` vector, with person ID and selector in slots 0 and 1.
- `research/evidence/native-person-face-rendering-analysis.json` identifies the saved `persons_face.re` vector type as `Int32[22]` and the slot-0 ID join.
- `src/native-save-import.mjs` imports only complete, signed-Int32 vectors; the face-save queue applies the same range check.

## Verification and limits

- Before the repair, the focused regression failed because `0x80000000` was accepted by `isValidGameSave`.
- Focused appearance-vector boundary regression: PASS after repair.
- Source/test syntax and scoped diff checks: PASS.
- Original build 1.368 archive reload remains unavailable. Matrix row 15 remains partial.
