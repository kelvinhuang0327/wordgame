# Sparse-repair person equipment projection

Date: 2026-11-11 (Asia/Taipei)

## Change

The partial native archive candidate for an exact sparse-load repair person now emits `equip: [-1, -1, -1, -1, -1]` only when the local state has five known-empty equipment slots. If any slot is unknown or occupied, the candidate omits `equip`, preserving uncertainty rather than serializing an inferred constructor default over gameplay state.

## Native evidence

The hash-pinned analyzer resolves `person.equip` at `+0xC8` as `Int32[5]`. The pinned `person..ctor` allocates the five-element array and calls `RuntimeHelpers.InitializeArray` with FieldInfo VA `0x1e57268`. Its same-build FieldRVA blob is 20 bytes, hash-matches its metadata name, and decodes to five `-1` values. The scanned `root.creatperson` and identified direct creator/helper bodies contain no direct `equip` field access or `setequip` call.

This proves the constructor value at the mapped sparse-repair point within the scanned route. It does not prove indirect, reflective, or later gameplay writes.

## Verification

- `python3 -B scripts/analyze_native_person_equipment_constructor.py`: PASS (`PASS_HASH_PINNED_PERSON_EQUIP_CONSTRUCTOR_FIELDRVA`).
- Sparse-repair import integration test: PASS, 1/1; 60 unrelated tests skipped. The repaired local person has five null equipment IDs and five known-slot markers.
- Partial archive-candidate projection test: PASS, 1/1; 62 unrelated tests skipped. It checks the five `-1` values and omission when a slot is unknown or occupied.
- The projected candidate survives the local native-save-directory codec round-trip with all five `-1` values intact.
- JavaScript and analyzer Python syntax checks: PASS.
- Full suite: NOT RUN. The installed original app bundle is present, but generated `.sa` acceptance and a controlled original-app reload were NOT RUN.

## Remaining scope

The candidate remains partial: indirect or later equipment mutations, complete person-row shape/order, `persons_face` runtime flush, native Dictionary ordering, generated `.sa` acceptance, and original-app reload remain unresolved. Matrix row 15 remains `PARTIAL_MODELED`; this increment does not close 27/27 or establish original-app gameplay equivalence.
