# Event 58 missing-refriend lookup boundary

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-58 handler enters `person.clearrefriends` before selection. The pinned helper reads each refriend ID and resolves it through `Dictionary<Int32, person>.get_Item` at `0x00B46EB8` → `0x00CC027C`. It removes dead/self entries with `List.RemoveAt` and revisits the shifted index. A missing key therefore throws during cleanup, before the event-selection draw or shared guest-event tail. Removals before the missing entry have already occurred.

## Repair

The prototype now processes `refriends` in native list order and applies each known dead/self removal before resolving the next entry. When the import and current roster provenance proves the person dictionary complete, a missing ID throws an error tagged with `KeyNotFoundException` and `System.Collections.Generic.KeyNotFoundException`. With incomplete provenance, it stops unresolved at that lookup while retaining any known cleanup prefix. Event 56 uses the same guarded exception helper.

The actor's `friends` list knownness check now occurs at its native access point, after the empty-refriends, reciprocal-friend, and age branches. This lets the empty and nonreciprocal paths reach their mapped tail without requiring a list that native code does not read on those paths.

The local error message and stack, exact Unity coroutine handling, and original-app replay remain unverified.

## Evidence

- `research/evidence/native-guest-event58-expiry-disassembly.txt` SHA-256 `d1d6e672f8c6e4a97d4fa102140979588abcc9a9acc0cd62d4513e718d1f2f8b`: `person.adday` calls `clearrefriends` before selection; the cleanup helper calls `Dictionary<Int32, person>.get_Item` at `0x00B46EB8` → `0x00CC027C` before its live/self test and `RemoveAt`.
- `research/evidence/native-guest-event58-expiry-analysis.json` SHA-256 `85e595b21126fd5e36936f3cbab232f83336293dac3fee544734bdf4f3047d8e`: hash-pinned event-58 entry and helper map.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt`` SHA-256 `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`: same-build `get_Item` missing-key path calls `ThrowHelper.ThrowKeyNotFoundException`.

## Verification

- `node --test --test-reporter=tap --test-name-pattern='event 58' test/game.test.mjs`: **10 passed, 456 filtered**.
- `node --test --test-reporter=tap --test-name-pattern='imported complete native dictionary preserves event56 missing-key exception|event56 keeps a missing-key lookup unresolved after an untracked roster mutation|event58 clearrefriends preserves its removal prefix before a proven missing-key exception' test/native-save-import.test.mjs`: **3 passed, 66 filtered**.
- `node --check src/game.mjs`, `node --check test/native-save-import.test.mjs`, and `git diff --check`: **PASS**.
- Controlled original-app event-58 replay was unavailable. Row 23 remains partial.
