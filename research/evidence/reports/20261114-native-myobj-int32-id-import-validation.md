# Native myobj Int32 ID validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `myobj.id` as `System.Int32` at `+0x10`; `equip`, `book`, and `legacy` inherit that field. The importer previously accepted any JavaScript integer for equipment and book IDs, while a malformed legacy ID could reach a game state that later failed save validation.

## Repair

- Equipment records with a negative or out-of-range ID are excluded and counted as unimported.
- Book and legacy rows with an invalid native ID fail import with a specific error instead of projecting an unrepresentable key. A book's Int32 author reference also permits only the `-1` unknown sentinel or a nonnegative Int32.
- Save validation bounds equipment `nativeId`, imported book IDs, and legacy IDs to nonnegative signed Int32. A book author may use the native `-1` unknown sentinel, otherwise it must fit Int32.

## Evidence and verification

- Cpp2IL declarations: `myobj.cs` SHA-256 `d1b11d9e19aab7bbf03ba6cafbd7e8f497d34ba99425480ab85aaac02b8a2be7`; inherited types: `equip.cs` `bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530`, `book.cs` `19908993326e5b1f0362ed46268bea57d934b4485e9f915075c5acb9f253bd7b`, and `legacy.cs` `947db4a972a264f71dd55686fea148fb92312ed13c27a7819bfc7a7ce0d73942`.
- Import and local-save boundary regressions, including invalid author sentinels: PASS (5 selected tests, 0 failed).
- Effect-vector, root-effect, and book-refresh consumers: PASS (5 selected tests, 0 failed).
- JavaScript syntax checks and scoped `git diff --check`: PASS.

## Limits

This validates local representation against the build 1.368 field types. No original-App malformed archive or native save/reload session was available. Matrix rows 7 and 15 remain partial.
