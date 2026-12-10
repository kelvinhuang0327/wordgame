# Native `persons0` live/dead import order

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned build 1.368/4 evidence separates serialized live and dead rows in `root.cutperson`. `root.loadgame` populates `dns.persons` from the live-person dictionary, and `root.ctoday` rebuilds `dns.persons0` by enumerating that dictionary and applying its live gate. The native enumerator walks backing `Entry[]` slots in ascending order. Therefore, locally retained non-live records must not be inserted into the modeled native `persons0` order.

The prior import-order proof treated any non-live source row as making order unknown. It could also assess a sparse repair using a combined local roster, even though native missing-key and temporary creator IDs belong to the live dictionary. The importer and game model now keep these identity sets separate.

## Changes

- Import order provenance records unique active live dictionary IDs, full local source-roster order, and known non-live IDs separately.
- Dense zero-based live IDs can retain proven order while known dead records stay in the local roster.
- Sparse repair calculates missing targets and temporary creator IDs from active live dictionary keys only. It remains unresolved if a target or temporary ID conflicts with a local-only non-live record.
- Duplicate IDs that cross the live/dead boundary remain unresolved. Sparse application validates the exact live/dead source roster before consuming RNG.
- Later order consumers recheck the partition, dead-row state, applied repair chronology, and complete roster membership before claiming parity.
- Event 55, event 65, and event 70 import fixtures now cover dense repeated rows with a dead roster member; existing sparse all-live cases remain unchanged.

## Verification

- `python3 scripts/analyze_native_event70_candidate_iteration.py`: PASS; hash-pinned load, split, enumerator, and `persons0` rebuild anchors remain consistent.
- `node --test --test-reporter=spec test/native-save-import.test.mjs`: PASS, 112/112.
- `node --test --test-reporter=spec test/game.test.mjs test/native-event65-expiry.test.mjs test/game-event71.test.mjs`: PASS, 622/622.
- `node --check src/game.mjs`, `node --check src/native-save-import.mjs`, and `node --check test/native-save-import.test.mjs`: PASS.
- `git diff --check`: PASS.

## Remaining gaps

This proves only the supported importer and exact sparse-repair model. Cross-boundary duplicate IDs, repair-ID collisions, arbitrary in-session remove/reinsert history, later creator secondary fields, Unity global RNG parity, and controlled build 1.368 input/output and save/reload acceptance remain unresolved. Matrix rows 15, 20, 21, and 27 remain `PARTIAL_MODELED`; this does not establish complete native behavior equivalence.
