# Native equipment face-list import validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed `equip` declaration identifies `facekey` at `+0x60` as
`List<String>` and `facevalue` at `+0x68` as `List<Int32>` in
`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs` (SHA-256
`bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530`). The
importer previously copied any arrays into the playable equipment projection,
and local save validation did not check their element types.

## Repair

- The importer validates each list against its declared element type and
  records independent `nativeFaceKeyKnown` / `nativeFaceValueKnown` markers.
- Missing or malformed lists project as empty arrays with the matching marker
  false. The decoded native archive row is not mutated.
- Local save validation checks both list element domains.
- Older imported local saves migrate missing certainty markers to unknown and
  replace malformed projected lists with empty arrays on a cloned save.

## Verification

- Regressions cover missing lists, wrong element types, Int32 overflow,
  fractional Int32 values, valid signed boundaries, raw-row immutability,
  save validation, and old-save migration immutability.
- Full `test/native-save-import.test.mjs` suite: 99 passed, 0 failed.
- Full `test/native-archive-view.test.mjs` suite: 99 passed, 0 failed.
- JavaScript syntax checks and `git diff --check` passed.
- No original-app save import/export or reload comparison was performed.

## Remaining status

Replica-matrix rows 7 (Equipment) and 15 (Save compatibility) remain
`PARTIAL_MODELED`. This increment validates these two list projections in the
local model only; it does not establish original build 1.368 save acceptance.
