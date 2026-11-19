# Native `_lg_work` Int32 vector import boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `person._lg_work` as `Int32[8]` at offset `+0x128`. The importer copied arbitrary arrays, and `refreshNativeLinggenWork` accepted every JavaScript integer without checking signed width. An overflow could therefore be treated as a usable native value in cday calculations.

## Repair

- Import marks `_lg_work` known only when it is exactly eight signed Int32 values; malformed or omitted vectors project to an empty unknown vector while the decoded source row stays intact.
- `refreshNativeLinggenWork` stops when that import marker is unknown and enforces the Int32 range on each usable value.
- Local save validation accepts only an empty unknown projection or an eight-slot vector containing signed Int32 values.

## Verification and limits

- Import regression covers underflow, overflow, fractional values, wrong length, null, all signed-boundary values, source immutability, local save validation, and prototype save/reload knownness.
- `node --test --test-reporter=spec --test-name-pattern='malformed _lg_work' test/native-save-import.test.mjs`: PASS, 1 selected test; 83 unrelated tests skipped.
- `node --test --test-reporter=spec --test-name-pattern='person\.cday divides lg_work6' test/game.test.mjs`: PASS, 1 selected test; 513 unrelated tests skipped.
- Type evidence: `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`, `public Int32[] _lg_work; //Field offset: 0x128`.
- This repairs local vector import and cday gating only. Controlled build 1.368 progression/save/reload remains unverified; matrix rows 3 and 15 remain partial.
