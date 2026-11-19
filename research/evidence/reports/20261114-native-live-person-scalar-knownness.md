# Native live-person family, level, and sex knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed build 1.368/4 Cpp2IL declaration identifies `person._fami`,
`person._level_l`, `person._level_s`, and `_sex` as `System.Int32`. The
live-person import boundary already requires `_fami` to be signed Int32, both
level values to be supported integer indexes, and `_sex` to be signed Int32
before constructing a local person. The projection preserved these values but
did not consistently record their certainty or the supported-sex mapping.

## Change

- Import now copies `_fami` directly and marks it known after the row validator
  has accepted its Int32 type.
- Import marks the realm/stage pair known after the validator has accepted
  both supported indexes.
- Import marks sex known only when the native code maps to supported sex 3 or 4;
  the original Int32 remains available as `nativeSexCode` when the mapping is
  unsupported.
- Local save validation now enforces Boolean `nativeSexKnown` and signed-Int32
  `nativeSexCode` domains. When the marker exists, supported codes 3/4 must be
  marked known and match `sexCode`; other Int32 codes must be marked unknown
  with a null supported-sex projection. The age, family, and level markers
  also require their corresponding nonnegative Int32 age, signed-Int32 family,
  or supported realm/stage pair.
- The sparse-load repair creator now retains native sex code `3` alongside its
  known sex projection.
- Regressions reject knownness/value contradictions for sex, family, level,
  and age, including a supported sex code mislabeled unknown, while checking
  imported and sparse-repair save validity.

This records certainty already established by the importer; it does not infer
additional native behavior or widen the accepted source schema.

## Verification and limits

- `node --test test/native-save-import.test.mjs`: 110/110 passed.
- `node --test test/native-event81-producer.test.mjs test/native-save-import.test.mjs`:
  130/130 passed.
- `npm test`: 1,297/1,297 passed.
- `npm run verify:native-save-current-import`: passed against the installed
  build 1.368 snapshot: 3,486 people imported, 0 rejected, 18 tables and 6 maps
  decoded, and the resulting local game save validated. The new field-level
  audit matched `_fami`, realm/stage, and supported-sex knownness to the raw
  source for all 3,486 people with 0 mismatches. The verifier confirms it did
  not write to the installed save or browser storage.
- `node --check src/game.mjs test/native-save-import.test.mjs
  test/native-event81-producer.test.mjs` and `git diff --check`: passed.
- Original build 1.368 runtime behavior and save/reload acceptance remain
  unverified. Replica-matrix row 15 remains `PARTIAL_MODELED`.
