# Event 55 clearfriends missing-key prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-55 handler calls `person.clearfriends` before candidate selection. That helper walks the source `friends` list in order and resolves each current ID through `dns.persons.get_Item` at `0x00B46C9C`. For a dead, self, or same-sex candidate it removes the current source-list entry at `0x00B46CFC`, backs up the loop index, and resumes at the shifted entry. A missing key later in the list therefore fails after earlier removals have already happened. The same-build `Dictionary.get_Item` implementation throws `KeyNotFoundException` for that missing key.

The previous prototype preflighted the entire friend list before calling `clearNativeFriends`, so an absent later person caused an unresolved return before applying known earlier removals.

## Repair

`clearNativeFriendsInNativeOrder` now resolves and processes each entry in sequence. It keeps completed removals if a later record is unavailable. When provenance proves the person dictionary is complete, the missing lookup throws a locally tagged `KeyNotFoundException`; with incomplete provenance, the event stops unresolved at that lookup. Event 55 reaches selection RNG only after the cleanup completes.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: `person.clearfriends` list loop, dictionary lookup at `0x00B46C9C`, direct removal at `0x00B46CFC`, and retry at the same index.
- `research/evidence/native-guest-event55-expiry-analysis.json`, SHA-256 `a97d95724e85bea29eaa1aab041aa83c3978ad41a7c5feb1fa6c90ddd896ccd7`: event 55 calls `clearfriends` before candidate selection; its fallback scan and event tail are independently pinned.
- `research/evidence/native-legacy-creation-analysis.json`, SHA-256 `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`: confirms the `clearfriends` branch gates and `defriends` effects.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt``, SHA-256 `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`: missing-key exception path for `Dictionary.get_Item`.

## Verification and limits

- Event-55 focused selection: **10 passed**.
- Direct `native clearfriends` regressions: **4 passed**.
- Event-65 expiry regressions, which also use the shared cleanup helper: **14 passed**.
- `node --check` for `src/game.mjs` and `test/game.test.mjs`, plus `git diff --check`: **PASS**.
- Controlled original-app replay was unavailable. The local error tag does not reproduce native exception text or stack; row 21 remains partial.
