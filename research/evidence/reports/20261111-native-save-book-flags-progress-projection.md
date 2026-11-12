# Native save flags, book IDs, and writing-progress projection

Date: 2026-11-11 (Asia/Taipei)

Status: `PASS_KNOWN_LIST_VALIDATION_AND_ARCHIVE_PROJECTION; PASS_FOCUSED_556_OF_556; PASS_FULL_SUITE_1047_OF_1047_CURRENT_TREE; ORIGINAL_APP_ZIP_ACCEPTANCE_UNVERIFIED; ROW15_ROW17_REMAIN_PARTIAL`

## Scope

This increment closes a bounded save-projection gap for rows 15 (save compatibility) and 17 (sect-wide technique writing). It projects only known, valid native `flags`, `books`, and `_writenum` data into copied live-person rows or newly appended death snapshots. It does not claim that the installed app accepts the resulting `.sa` ZIP.

## Native evidence

The same-build `person.cs` declares `onchange` as Boolean at `+0x10`, `books` as `List<Int32>` at `+0xB8`, `flags` as `List<Int32>` at `+0xE0`, and `_writenum` as Int32 at `+0xF0`. It also declares children and apprentices at `+0xA8` and `+0xB0`.

`person.set_writenum` stores its argument at `+0xF0` and writes `true` to `onchange` at `+0x10`. The `root.ccrect1` tick path calls this setter after incrementing the counter and again with zero before `root.creatbook` at completion. `person.addflag` mutates the flags list and writes `onchange=true`. This report does not infer that every direct List.Remove operation marks the person dirty.

Source hashes:

- `person.cs`: `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`
- `person.txt`: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`
- `root.txt`: `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`

## Prototype behavior

- Import preserves `flags` only when every element is an Int32. Signed values are retained; an omitted or malformed list stays unknown. An explicit empty list remains known.
- Import preserves `books` only when every element is a nonnegative Int32. An omitted or malformed list stays unknown; an explicit empty list remains a known zero count.
- Existing progress import semantics remain: omitted `_writenum` defaults to native zero; supported persisted values are 0–359; malformed or out-of-range values are rejected.
- Archive projection writes known `flags` and `books` lists without changing order. Unknown or malformed source/local lists are not overwritten.
- Archive projection compares `_writenum` against its native zero default. It preserves an omitted zero field, writes changed progress, and carries the setter dirty flag to live rows and new death snapshots.
- Each local writing tick marks the author `nativeOnChange=true`, matching `set_writenum`.
- Source rows remain immutable. Live rows and death snapshots survive the native directory codec round-trip in the focused regression.

## Verification

Syntax checks passed for `src/native-save-import.mjs`, `src/native-archive-view.mjs`, and `src/game.mjs`.

Focused command:

```sh
node --test --test-reporter=tap test/native-save-import.test.mjs test/native-archive-view.test.mjs test/native-archive-ui.test.mjs test/game.test.mjs
```

Result: 556 passed, 0 failed, 0 skipped. This includes malformed-list knownness, writer dirty-flag behavior, live/death projection, source immutability, and codec round-trip.

The complete project suite also passes: `npm test` reports 1047 passed, 0 failed, 0 skipped on Node v20.19.5 at 2026-11-11 02:50 Asia/Taipei. This covers the current source tree, including this increment.

Current source/test SHA-256:

- `src/native-save-import.mjs`: `ec95571f8e4059afb96dcc8622e2d0936ac68afc86c0869b8f4672953eb6f084`
- `src/native-archive-view.mjs`: `3201f0d13eff9d442124c591569e6d017948c5651cf085c8bc440603c3cd7a24`
- `src/game.mjs`: `d110145c2da74b29cb89eca36fe02feb3badd51d4e3e6216af996475cb9f8d2a`
- `test/native-save-import.test.mjs`: `f9ccb2d76abc6ab73082991affa25c3353c71fe51cd4794bd161cf8824fcf8f7`
- `test/native-archive-view.test.mjs`: `9534edbfbdb078e9d6482fa9e53276973c2f650b0465c60fee1eab53712a08eb`
- `test/game.test.mjs`: `cfa091d1c0190ef3a0624d0d6acc667ba839730c13cbe777315fd45691143a45`

## Remaining gap

The installed original app has not loaded or re-saved a ZIP containing these projected changes. Rows 15 and 17 remain partial for original-app acceptance, complete save semantics, RNG parity, and complete book-generation output.
