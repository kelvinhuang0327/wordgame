# Native person ID Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `person.id` as `System.Int32` at offset `+0x28`. The playable ID allocator produces nonnegative IDs, but both `isValidGameSave` and `validLivePersonRecord` accepted any JavaScript integer. A local fresh-game save therefore passed validation with a real person ID of `-1` or `0x80000000`.

The native importer eventually rejected these IDs through later repair/save checks, but only after treating the source rows as valid. The import boundary did not state the person-ID contract directly.

## Repair

- `isValidGameSave` now requires every disciple ID to be a nonnegative signed Int32.
- The native importer applies the same check in `validLivePersonRecord` before building its playable roster.
- The signed Int32 maximum remains valid; `-1` remains a missing-reference sentinel, not a real person ID.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `public int id`.
- `src/game.mjs` `allocateNativePersonIdFromSet` allocates from nonnegative dictionary keys and caps IDs at `0x7fffffff`.
- The native import and sparse-repair paths preserve zero-based/dense and sparse nonnegative IDs, respectively.

## Verification and limits

- Before the repair, `isValidGameSave` returned true for both `id=-1` and `id=0x80000000` in a fresh-game fixture.
- The ID-boundary regression covers 0, `0x7fffffff`, -1, and `0x80000000`.
- Focused save-ID and history-array tests: PASS (2 selected).
- `test/native-save-import.test.mjs`: PASS (72/72), including the early rejection of negative and overflowing source IDs and existing sparse-ID repair cases.
- Source syntax and scoped diff checks: PASS.
- Original build 1.368 save import/reload remains unavailable. Matrix rows 4 and 15 remain partial.
