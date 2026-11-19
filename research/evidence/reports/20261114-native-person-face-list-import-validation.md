# Native person face-list import validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed Cpp2IL `person` declaration identifies `facekey` at `+0x30` as
`List<String>` and `facevalue` at `+0x38` as `List<Int32>` in
`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` (SHA-256
`19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`). The
importer previously copied any arrays into the local person projection, and
the local save validator did not enforce their element types.

## Repair

- Import validates each list independently and records
  `nativePersonFaceKeyKnown` / `nativePersonFaceValueKnown`.
- Missing or malformed lists use empty local projections with the matching
  marker false; the exact decoded row remains in `nativeImportedRecord`.
- Save validation enforces string and signed-Int32 element domains and checks
  the constructor-specific paired-list invariant when
  `nativePersonFaceListsKnown` is true.
- Older imported local saves mark missing provenance unknown and sanitize
  malformed projections on a clone without modifying the caller's save.

## Verification

- Import regressions cover missing and malformed lists, Int32 overflow,
  fractional values, both signed boundaries, source-row preservation, save
  validation, and old-save migration immutability.
- Full `test/native-save-import.test.mjs` suite: 101 passed, 0 failed.
- Full `test/native-archive-view.test.mjs` suite: 99 passed, 0 failed.
- JavaScript syntax checks and `git diff --check` passed.
- No original-app save import/export or reload comparison was performed.

## Remaining status

Replica-matrix row 15 (Save compatibility) remains `PARTIAL_MODELED`. This
increment validates the local projection's declared list types; it does not
establish original build 1.368 deserialization or save/reload behavior.
