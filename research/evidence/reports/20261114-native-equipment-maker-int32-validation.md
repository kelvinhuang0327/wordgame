# Native equipment maker Int32 validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed Cpp2IL `equip` declaration identifies `maker` at offset `+0x3C`
as `System.Int32` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/equip.cs`,
SHA-256 `bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530`).
The importer previously retained any JavaScript integer, and `isValidGameSave`
also accepted any integer. Thus values outside the native signed 32-bit domain
could pass local save validation despite not being representable in the source
field.

## Repair

- Equipment import now preserves `maker` as known only when it is signed Int32.
- Invalid or missing values use the existing `-1` safe projection and carry
  `nativeMakerKnown: false`; the decoded source row is left untouched.
- Local save validation enforces the signed Int32 domain.
- Migration of older imported saves marks maker provenance unknown and repairs
  out-of-domain projections to `-1` on a cloned save, leaving caller data intact.

## Verification

- Import coverage checks both Int32 boundaries, overflow in both directions,
  fractional and string values, raw-row immutability, and local save validity.
- Migration coverage checks the overflowing legacy value, unknownness, valid
  migrated save, and input immutability.
- Focused `test/native-save-import.test.mjs` run: 3 passed, 95 skipped, 0 failed.
- `node --check` passed for `src/game.mjs`, `src/native-save-import.mjs`, and
  `test/native-save-import.test.mjs`; `git diff --check` passed.
- No original-app import/export or reload comparison was performed.

## Remaining status

Replica-matrix rows 7 (Equipment) and 15 (Save compatibility) remain
`PARTIAL_MODELED`. This increment validates the local `maker` projection only;
it does not establish full equipment-field parity or build 1.368 save acceptance.
