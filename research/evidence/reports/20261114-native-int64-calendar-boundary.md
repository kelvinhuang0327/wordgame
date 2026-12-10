# Native Int64 calendar and save boundary

Date: 2026-11-14 (Asia/Taipei)

## Evidence

The same-build `mydicint` declaration stores values in `Dictionary<String,
Int64>`; its getter and setter also use `Int64`. `root.ints` is a `mydicint` at
`root +0xA8`. The pinned calendar trace shows `root.addday` increments
`ints["time"]`, while `root.redate` derives and stores `ints["year"]` from that
counter. These fields are not signed Int32 fields.

The native history writer separately stores the year through an `Int32[]`
slot. The pinned ARM64 store retains the signed low 32 bits. This projection
must not narrow the live calendar counter or its persisted Int64 map.

## Repair

- Added a lossless JSON number parser/serializer. Safe integers remain
  JavaScript `Number`; larger integer lexemes in the signed Int64 range become
  `BigInt` and serialize back as exact standard JSON number tokens.
- Native `ints` and `sf` `.sa` maps use that codec on import and export. Values
  outside signed Int64 are rejected; unsafe in-memory JavaScript `Number`
  values are not accepted as exact Int64 substitutes.
- Native import preserves exact Int64 map entries, derives nonnegative time,
  year, month, and xun with integer arithmetic, and narrows only the history
  year projection to signed Int32.
- Calendar progression, save validation, legacy migration, localStorage,
  IndexedDB serialized records, downloaded saves, and the local import/export
  API now retain exact integer tokens. Existing safe-range saves remain
  compatible.
- Negative native `time` retains the existing gameplay projection to time 0;
  the source integer map itself remains available until the next time write.

## Verification

- `node --test` focused set for Int64 utility, native save codec, native import,
  game, and UI: **823 passed, 0 failed, 0 skipped**.
- The tests cover signed Int64 minimum/maximum, exact encrypted `.sa` round
  trips, a time near Int64 maximum, BigInt calendar increment, local JSON
  save/reload, writer lookup through the signed low-Int32 projection, and
  rejection of unsafe in-memory `Number` values. Advancing at Int64 maximum
  fails closed before changing the game state because the wrapped negative
  calendar path is not modeled.
- JavaScript syntax checks and scoped `git diff --check` pass.
- No build 1.368 native App was available for runtime comparison. Rows 5 and
  15 therefore remain partial; this change establishes local codec and state
  behavior, not complete App equivalence.
