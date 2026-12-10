# Native save projection Int32 boundary repair

Date: 2026-11-14 (Asia/Taipei)

## Scope

This increment hardens local save validation for fields whose build 1.368 source types and importer/archive mappings are explicit. It does not claim native-App import/reload acceptance.

## Repairs

`isValidGameSave` now checks:

- `person.tags`: signed Int32 values, matching `person.tags : List<Int32>`.
- `person.age`: nonnegative signed Int32, matching `_age : Int32`.
- `person.fami`: every non-null projection is signed Int32, even when knownness is absent; `nativeFamiKnown=true` still requires a concrete value.
- `person.nativeAppearance`: signed Int32 entries in the 22-slot vector.
- `person.feel` and `person.dan`: signed Int32, matching `_feel` and `_dan`.
- `person.attack` and `person.maxAttack`: signed Int32 and nonnegative signed Int32, respectively; the explicit fresh pre-cday zero state remains accepted.
- `equipment.nativeOwner`: signed Int32 at least `-2`, preserving native unassigned sentinels; `nativeOwnerRaw` source snapshots also require signed Int32 when present.

The shared signed-Int32 predicate is in `src/game.mjs`; one focused regression per field group is in `test/game.test.mjs`.

## Evidence

- Cpp2IL `person.cs` and `equip.cs` provide the scalar/list field types and offsets.
- `native-person-face-generation-disassembly.txt` and `native-person-face-rendering-analysis.json` identify the saved `persons_face.re` payload as `Int32[22]`.
- The native importer and archive projection enforce the same domains for tags, face vectors, and equipment owners.
- Each regression failed before its corresponding validator change by accepting a value outside the native signed-Int32 domain.

## Verification

- Focused save-boundary regressions: 7 passed, 0 failed; 544 unrelated tests filtered by name.
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: PASS.
- Scoped `git diff --check`: PASS.
- Evidence report whitespace check: PASS.
- Full suite and controlled build 1.368 save/reload were not run; the original app is unavailable.

Replica-matrix row 15 remains `PARTIAL_MODELED`. The remaining archive, ordering, other-build schema, and original-App acceptance gaps are not resolved by these validator checks.
