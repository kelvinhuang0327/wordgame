# Event 34 ordered defriends prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-34 expiry prototype preflighted the complete friends and refriends relationship state before applying either cleanup. That skipped source-side removals already performed by native `person.defriends` when reciprocal data later became unavailable.

The pinned `person.clearfriends` path calls `person.defriends` at `0x00B46D70`. In `defriends`, the source friends list is updated at `0x00B405E4` before the candidate is resolved through `Dictionary.get_Item` at `0x00B40620`; the reciprocal refriends list is then updated at `0x00B40644`. A later missing or unresolved reciprocal input therefore follows an already-completed source-side mutation.

## Repair

Event-34 expiry now processes clearfriends first and clearrefriends second, entry by entry. It preserves source-side removals when a later friend key is missing or reciprocal refriends state is unknown, reports a partial cleanup prefix, and stops before candidate selection. A complete list still reaches the existing event-34 candidate path.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: clearfriends call to defriends and the ordered source-list removal, dictionary lookup, and reciprocal-list removal instructions.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/List`1.txt``, SHA-256 `7a3f5c9890643bd3b428fc555770f5091ca5389577fe7fe2b1b4835facb7018d`: same-build `List<T>.Remove` implementation.
- `test/game.test.mjs`: event-34 regressions cover the removal prefix before a later missing friend key and the source-side mutation before unknown reciprocal refriends data.

## Verification and limits

- `node --test --test-reporter=tap --test-name-pattern='event 34' test/game.test.mjs`: **14 passed**, 456 unrelated tests filtered.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Controlled original-app event-34 replay was unavailable. Callback eligibility, full Unity RNG order, and overall app equivalence remain unverified.
