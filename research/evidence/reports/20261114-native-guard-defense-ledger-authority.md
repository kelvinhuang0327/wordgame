# Native guard defense ledger authority

Date: 2026-11-14

## Scope

This increment fixes one local consistency defect in replica-matrix row 11,
`Guard formation and defense`. It does not claim the row is complete or that
the prototype matches the original app.

## Evidence

`research/evidence/native-defense-formation-analysis.json` records that the
native guard display and repair paths read `root.ints["def"]`, and that
`root.checkprot` reads and mutates the same key. The recovered
`mydicint.get_Item` behavior returns the stored integer when present and zero
when the key is missing. The importer already applies that default when it
builds `game.guardFormation`.

Before this increment, later reads in the prototype used only the local
`game.guardFormation.defense` projection. A retained native integer map could
therefore disagree with the value native code would read, including when the
map had no `def` key.

## Change

`src/game.mjs` now reads guard defense from `nativeSaveMaps.ints.def` whenever
that native map exists, with zero as the missing-key default. Without a native
map, it retains the local prototype fallback. The guard display, repair
calculation, type-0 checkprot, and event-63 checkprot share this read path;
mutations continue to synchronize the local projection and native ledger.

Regression coverage checks stale local data against a missing native key for
guard display/repair, annual type-0 defense resolution, and event-63 defense
resolution.

## Verification

- Focused `test/game.test.mjs` run: 8 passed, 515 skipped, 0 failed.
- `node --check src/game.mjs`: passed.
- `node --check test/game.test.mjs`: passed.
- `git diff --check`: passed.
- The original app was unavailable; no controlled native runtime replay was
  performed.

## Remaining status

Row 11 remains `PARTIAL_MODELED`. The existing matrix still lists unresolved
Unity RNG/timer parity, incomplete native records and relationship data,
original-app display/event comparison, and remaining event fallout. This
increment establishes only the native defense key's authority and missing-key
default in the local implementation.
