# Sparse-repair face-list queue boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

The sparse `root.loadgame` repair creates and rekeys missing people before its later `personsface` lookup. That pass passes the lookup's `Int32[]` out-vector to `root.savenewface` with `dns.root0` as the receiver. The mapped `savenewface` body serializes the vector with `JsonUtility.ToJson` and appends the resulting string to `dns.saveface.re`.

Cpp2IL declares `person.facekey` as `List<String>` at `+0x30` and `person.facevalue` as `List<Int32>` at `+0x38`. The hash-pinned `savenewface` instruction scan finds no non-stack memory references at either offset. This closes the direct-access gap for this mapped post-repair queueing call and supports preserving the constructor-empty custom lists in the sparse-repair candidate.

## Scope

This evidence does not rule out indirect or reflective writes elsewhere, unexpanded helper behavior, other runtime writers, later gameplay mutations, complete JSON row parity, or generated `.sa` acceptance by the original app. The candidate and replica-matrix row 15 remain partial.

## Matrix reference integrity

The same evidence audit found six existing whitespace-joined reference pairs in matrix rows 5, 11, 15, and 26. Their twelve paths all existed; the delimiters were changed to the matrix's `|` separator without dropping any references or changing row statuses. The refreshed matrix check passes with 27 rows, 7 columns, 2,106 references, no missing paths, and 319 parsed evidence JSON files.

The root `replica-unknowns.md` copy also differed from `research/evidence/replica-unknowns.md` in seven stale text locations. It is now synchronized to that newer evidence copy, including the equipment repair flag correction and the full signed-Int32 `_writenum` description; the two copies are byte-identical again.

## Verification

- `python3 -B scripts/analyze_native_person_face_lookup_miss.py`: PASS; checks the pinned source hashes, field declarations, `loadgame` argument flow, serializer/list-append instruction sites, and absence of direct `facekey`/`facevalue` offset references in `savenewface`.
- Focused `native-save-import` and `native-archive-view` sparse-repair regressions: PASS, 3 selected; 210 unrelated cases filtered. They verify local constructor provenance, emitted candidate lists, and face-row archive projection/codec round-trip.
- `node --check src/game.mjs`, `node --check src/native-archive-view.mjs`, `python3 -m py_compile scripts/analyze_native_person_face_lookup_miss.py`, and `git diff --check`: PASS.
- These are prototype and static-analysis checks; the original app was unavailable.
