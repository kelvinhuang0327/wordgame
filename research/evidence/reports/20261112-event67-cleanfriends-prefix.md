# Event 67 modeled clearfriends prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-67 expiry prototype used `nativeClearFriendsInputStatus` to validate every friend reference before running `clearfriends`. That preflight returned on a later missing ID without applying an earlier known removal. The pinned same-build `person.clearfriends` method looks up each current friend ID through `Dictionary.get_Item`, applies `RemoveAt` when its per-entry gates match, then retries the shifted list position. Earlier removals therefore remain when a later lookup is missing.

## Repair

The modeled event-67 expiry now executes the progressive `clearfriends` helper directly. It preserves known removals and reports a partial cleanup prefix when a later friend record is absent from the local projection. It returns unresolved before event selection or follow-up work.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: `person.clearfriends` entry at `0x00B46B6C`; `Dictionary.get_Item` at `0x00B46C9C` precedes the candidate field checks; `List.RemoveAt` and same-index retry are visible at `0x00B46CFC`–`0x00B46D14`.
- `test/native-event67-expiry.test.mjs`: the new two-entry case removes a known same-sex friend, then stops at a later missing ID and records one removal.

## Verification and limits

- `node --test test/native-event67-expiry.test.mjs`: **5 passed**.
- `node --check src/game.mjs`, `node --check test/native-event67-expiry.test.mjs`, and `git diff --check`: **PASS**.
- The controlled original-app event-67 expiry callback is unavailable. This change repairs the existing modeled path using the pinned clearfriends helper semantics; it does not establish event-67 callback or overall gameplay parity.
