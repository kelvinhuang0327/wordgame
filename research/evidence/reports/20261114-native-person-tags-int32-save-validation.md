# Native person tags Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

`person.tags` is a native `List<Int32>` at offset `+0xC0`. The native importer accepts a tags list as known only when every value is signed Int32, and the archive projection applies the same bound. `isValidGameSave` previously checked only `Number.isInteger`, so a local save with an out-of-range integer tag passed validation.

## Repair

- Added a shared signed-Int32 predicate to save validation.
- `isValidGameSave` now rejects tag values below `-0x80000000` or above `0x7fffffff`; both signed endpoints remain representable.
- Added a regression for both endpoints and both overflow directions.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `public List<Int32> tags` at `+0xC0`.
- `src/native-save-import.mjs` filters native tags through `isInt32` and marks the list known only if every value passes.
- `src/native-archive-view.mjs` projects the list through its signed-Int32 validator.

## Verification and limits

- Before the repair, the focused regression failed because `0x80000000` was accepted by `isValidGameSave`.
- Focused signed-Int32 tag-boundary regression: PASS.
- `node --check` for `src/game.mjs` and `test/game.test.mjs`: PASS.
- Scoped `git diff --check`: PASS.
- Original build 1.368 save import/reload is unavailable; this validator result does not establish native-app parity. Matrix row 15 remains partial.
