# Sparse-repair person history projection

Date: 2026-11-11 (Asia/Taipei)

## Change

This was the initial constructor-history projection. It is superseded by the 2026-11-12 row-schema correction: the current candidate omits runtime `history` because the key is absent from every observed live-person row, and conditionally emits only `_history: []` for a known constructor-empty cache. See `20261112-native-person-row-schema-order-correction.md` and `20261111-native-sparse-repair-history-cache-projection.md` for the current rule.

The hash-pinned constructor analyzer verifies `person._history` (`List<String>`, +0x48) and `person.history` (`List<Int32[]>`, +0x50), their allocations and empty-list constructors, and the mapped creator/helper access scope. That evidence establishes constructor state only; it does not establish later cache population or full event-writer behavior.

Two downstream analyzer assumptions were stale and have been refreshed: the startgame consumer now pins the expanded constructor report and reads the constructor's per-field `eventnum` sentinel; the W2 certainty analyzer now matches the current preserved-book refresh gate.

## Evidence and verification

- `python3 -B scripts/analyze_native_person_constructor_defaults.py`: PASS; constructor history fields and creator/helper access scan are included in the hash-pinned report.
- `python3 -B scripts/analyze_native_startgame_static_consumers.py`: PASS.
- `python3 -B scripts/analyze_native_fresh_founder_work_rates.py`: PASS.
- `python3 -B scripts/analyze_native_w2_work2_certainty.py`: PASS.
- Sparse-repair import integration test: PASS, 1/1; 60 unrelated tests skipped.
- Partial archive-candidate projection test at the time of this report: PASS, 1/1; 62 unrelated tests skipped. The later schema-correction test verifies the current behavior: runtime `history` is omitted and `_history` is gated separately.
- JavaScript syntax checks for the changed modules and tests, and Python compilation for the constructor analyzer: PASS.
- Full suite: NOT RUN. Original-app `.sa` reload acceptance and controlled history serialization remain unverified.

## Remaining scope

This is another bounded row-15 projection increment. `_history` cache state, creator/helper effects outside the scanned call boundary, complete live-person row shape/order, `persons_face` runtime flush semantics, generated `.sa` acceptance, and original-app reload remain unresolved. Matrix row 15 stays `PARTIAL_MODELED`; this does not close 27/27 or establish original-app gameplay equivalence.
