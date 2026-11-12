# Event 56 clearenemy missing-key prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The native event-56 expiry handler calls `person.clearenemy` before selecting an enemy. In `clearenemy`, each current enemy ID is resolved through `Dictionary.get_Item` before its fields and source friendship are checked. A qualifying entry is removed immediately with `List.RemoveAt(index)`; the loop then advances its forward index, skipping the item shifted into that index. If a later lookup fails, earlier removals remain applied.

The prototype previously traversed a copy and committed the cleaned list only after the whole pass. A missing later ID therefore discarded removals already performed by the native method.

## Repair

Event 56 now applies each known `RemoveAt` directly to the actor's enemy list in native forward-index order. If a later ID is absent from an incomplete local projection, the result stops unresolved at that lookup while preserving the known removal prefix and before consuming selection RNG. If complete same-build dictionary provenance proves the key absent, the prototype throws its locally tagged `System.Collections.Generic.KeyNotFoundException` at that boundary, with the earlier list removal retained.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: `person.clearenemy` entry at `0x00B46958`, dictionary lookup at `0x00B46A8C`, immediate `List.RemoveAt` at `0x00B46B34`, then forward-index increment.
- `research/evidence/native-guest-event56-expiry-analysis.json`, SHA-256 `bbebeed106508d9044cc7cffccd6976b38bd7b61a046e527360139c6c0082f5f`: records the clearenemy removal predicates and forward-index skip.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt``, SHA-256 `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`: same-build missing-key exception behavior used by the guarded typed-throw model.

## Verification and limits

- `node --test --test-reporter=tap --test-name-pattern='event 56( |$)' test/game.test.mjs`: **13 passed**, 456 unrelated tests filtered.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- The tests cover both an incomplete projection (preserve prefix and return unresolved before RNG) and a complete-provenance missing key (preserve prefix and throw before RNG).
- Controlled original-app replay and the full test suite were not run. Row 22 remains partial; this does not establish full event-56 parity or overall app equivalence.
