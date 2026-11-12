# Sparse-repair person custom face lists

Date: 2026-11-11 (Asia/Taipei)

## Change

The partial archive candidate for a mapped sparse-load repair person now carries `facekey: []` and `facevalue: []` when its constructor provenance is known, both arrays have their native element types, and their lengths match. Unknown provenance or malformed/mismatched arrays omit both fields. The sparse-repair unknown list now excludes these two constructor-backed empty lists.

These custom lists are distinct from the appearance vector persisted in `persons_face` and its `savenewface` queue.

## Native evidence

The hash-pinned `person.cs` declarations map `person.facekey` to `List<String>` at `+0x30` and `person.facevalue` to `List<Int32>` at `+0x38`. The pinned `person..ctor` allocates and constructs both lists, then stores them at those offsets. The generic `List<T>` parameterless constructor installs the empty-items array without writing `_size`; `get_Count` reads `_size`, so a fresh list has Count zero.

The analyzer pins the sparse-repair `root.creatperson` call to `person..ctor`, `creatname`, `set_linggen`, `addtag`, and `addbookeff`, then scans each identified direct creator/helper body using the method's pinned person receiver register. It finds no direct stores to either person list. Same-offset global/root accesses are excluded from the person-field result by that receiver check.

## Verification

- `python3 -B scripts/analyze_native_person_face_custom_lists.py`: PASS (`PASS_HASH_PINNED_PERSON_FACE_CUSTOM_LIST_CONSTRUCTOR`).
- Sparse-repair import integration test: PASS, 1/1; 60 unrelated tests skipped. It verifies empty local lists, constructor provenance, and that these fields are no longer reported as unknown on this route.
- Partial archive-candidate projection test: PASS, 1/1; 62 unrelated tests skipped. It verifies the empty fields, omission when provenance is unknown, and preservation through the local native-directory codec round-trip.
- JavaScript and analyzer Python syntax checks: PASS.
- Full suite: NOT RUN. Generated `.sa` acceptance and controlled original-app reload remain unverified.

## Remaining scope

The scan does not cover reflective or unexpanded indirect writers. It does not establish custom-list semantics beyond this constructor state, `persons_face` flush ordering, complete person-row shape/order, generated `.sa` acceptance, or original-app reload. Matrix row 15 remains `PARTIAL_MODELED`.
