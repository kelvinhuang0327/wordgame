# Event 56 missing-target lookup boundary

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-56 native handler selects an enemy ID from the source's `enemy` list, then directly indexes `dns.persons` through `Dictionary<Int32, person>.get_Item` at `0x00B0FC80` → `0x00CC027C`. The pinned handler slice has no `ContainsKey` check between selection and that lookup. The same-build dictionary method calls `ThrowHelper.ThrowKeyNotFoundException` when the key is absent; `root.checklive` and the shared guest-event tail occur after the lookup.

The prototype previously treated an enemy ID missing from its local roster as a non-live target and scheduled the shared follow-up. That continued past a native lookup failure and invented later behavior.

## Repair

`advanceNativeGuestEvent56Expiry` now returns an unresolved missing-record outcome at the lookup boundary. It preserves the already-applied `clearenemy` result and consumed selection draw, and does not run checklive, history, injury, compensation, or the guest-event follow-up for a missing target. Duplicate local IDs remain unresolved as before.

The prototype does not emulate the native exception type, message, stack, or process-level handling. This repair only prevents the prototype from synthesizing post-lookup effects for a dangling enemy ID.

## Evidence

- `research/evidence/native-guest-event56-expiry-disassembly.txt` SHA-256 `bf008b282a2e91531a2c91dcf286ec64534eb1ff761a03710f4a6c80a39f01a9`: event-56 selection and direct dictionary indexer call at `0x00B0FC80`.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt`` SHA-256 `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`: same-build `get_Item` at `0x00CC027C` and `ThrowHelper.ThrowKeyNotFoundException` path.
- `research/evidence/native-guest-event56-expiry-analysis.json` now records this missing-key boundary and source digest.

## Verification and limits

- Static source/evidence review only; no product tests were added or run.
- Original-app event-56 replay remains unavailable. Event 56 and the 27-row project remain partial; this does not establish original-app equivalence.
