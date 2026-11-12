# Native save relationship-list projection

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica matrix rows 13 and 15: project known relationship-list changes from
the local roster into copied `livepersons_n_value` rows and newly appended
death snapshots.

## Native field and setter evidence

- The build 1.368/build 4 `person.cs` declares `children`, `apprentices`,
  `friends`, `refriends`, and `enemy` as `List<Int32>` at offsets `0xA8`,
  `0xB0`, `0x140`, `0x148`, and `0x150` respectively.
- The matching `person` ISIL writes `onchange` at `+0x10` from both records in
  `setfriends` and `setenemy`. `setmaster`, `setmother`, and `setfather` also
  mark both participating records after the relationship update.
- The importer proves `nativeFriendsKnown` and `nativeEnemyListKnown` only for
  arrays containing valid nonnegative Int32 IDs. `nativeRelationshipsKnown`
  additionally requires all relationship scalar IDs and all five lists to be
  valid and unique; omitted or malformed data is not treated as empty.
- Native evidence SHA-256: `person.cs`
  `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`;
  `person.txt`
  `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`;
  `native-save-import.mjs`
  `19e5e295d746c9aacef3d4d8b77238942803a09267e0c1b4bb3d3cb4622e91e2`.

## Projection behavior

- Each list is projected only when its corresponding completeness marker is
  true and both source and local arrays contain only nonnegative Int32 IDs.
  Source order is retained; incomplete or malformed data stays untouched.
- A changed known family code or relationship list marks a copied live row's
  boolean `onchange` true, matching the mapped setter side effect.
- Newly appended death snapshots now preserve that inferred setter dirty flag
  even when the local imported `nativeOnChange` value is stale or the source
  row's flag is absent. This closes an overwrite in the death-snapshot wrapper
  that otherwise replaced the helper's `onchange=true` with the stale value.
- The source archive remains immutable. The native directory codec round-trip
  preserves all five lists and the dirty flag.

## Verification

- Command: `node --test --test-reporter=spec test/native-archive-view.test.mjs test/native-archive-ui.test.mjs`
- Result: 58 passed, 0 failed, 0 skipped.
- New regressions cover all five list mappings, order preservation, codec
  round-trip, unknown completeness, invalid local IDs, source immutability,
  live rows, and death snapshots with source `onchange` false, true, or absent.
- Current source SHA-256: `src/native-archive-view.mjs`
  `4a06782663b684910531a8f88b744a4fddd61cc5648d281785d9d23a8dda0f22`;
  test SHA-256: `test/native-archive-view.test.mjs`
  `c1d33c1c1022adba3c53866c9f0033b17a34aaf95bd2385e92bb07061cb607a6`.

## Limits

The full test suite was not rerun after this increment. The installed app has
not loaded a generated `.sa` archive, and original-app relationship persistence
and reload behavior remain unverified. Rows 13 and 15 remain
`PARTIAL_MODELED`; this is prototype projection coverage, not save or gameplay
parity.
