# Event 56 missing-target lookup boundary

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-56 native handler selects an enemy ID from the source's `enemy` list, then directly indexes `dns.persons` through `Dictionary<Int32, person>.get_Item` at `0x00B0FC80` → `0x00CC027C`. The pinned handler slice has no `ContainsKey` check between selection and that lookup. The same-build dictionary method calls `ThrowHelper.ThrowKeyNotFoundException` when the key is absent; `root.checklive` and the shared guest-event tail occur after the lookup.

The prototype previously treated an enemy ID missing from its local roster as a non-live target and scheduled the shared follow-up. That continued past a native lookup failure and invented later behavior.

## Repair

The initial local repair returned an unresolved missing-record outcome at the lookup boundary. It preserved the already-applied `clearenemy` result and consumed selection draw, and did not run checklive, history, injury, compensation, or the guest-event follow-up for a missing target. Duplicate local IDs remained unresolved as before.

## Follow-up: complete dictionary missing-key behavior

When the current native-person order is proven, no imported person rows were rejected, load repair is complete, and the recorded base count plus tracked post-load insertions matches the current roster size, a selected ID absent from that roster now throws an `Error` tagged with the pinned `KeyNotFoundException` name and fully qualified native type. The error also carries the missing key. If any completeness condition fails, the function still returns an unresolved result; a partial projection is not treated as proof that the native dictionary key is absent.

The error message and JavaScript stack are local diagnostics, not claims of native message or stack parity. Unity coroutine/process handling remains unverified.

## Evidence

- `research/evidence/native-guest-event56-expiry-disassembly.txt` SHA-256 `bf008b282a2e91531a2c91dcf286ec64534eb1ff761a03710f4a6c80a39f01a9`: event-56 selection and direct dictionary indexer call at `0x00B0FC80`.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt`` SHA-256 `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`: same-build `get_Item` at `0x00CC027C` and `ThrowHelper.ThrowKeyNotFoundException` path.
- `research/evidence/native-guest-event56-expiry-analysis.json` now records this missing-key boundary and source digest.

## Verification and limits

- `node --test --test-reporter=tap --test-name-pattern='event 56 clears invalid enemy entries|event 56 keeps a missing selected enemy unresolved when dictionary completeness is unknown|event 56 throws the native missing-key type when complete dictionary provenance proves absence|event 56 keeps a missing selected enemy unresolved when import rejected person rows|event 56 rejects malformed enemy-selection and rescuer|advanceSeason dispatches event 56 expiry through the ordinary xun path' test/game.test.mjs`: **6 passed, 457 filtered**.
- `node --test --test-reporter=tap --test-name-pattern='imported complete native dictionary preserves event56 missing-key exception|event56 keeps a missing-key lookup unresolved after an untracked roster mutation' test/native-save-import.test.mjs`: **2 passed, 66 filtered**. These exercise the throw gate with metadata produced by the actual importer and prove an untracked post-import roster addition invalidates completeness.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Original-app event-56 replay remains unavailable. Event 56 and the 27-row project remain partial; this does not establish original-app equivalence.
