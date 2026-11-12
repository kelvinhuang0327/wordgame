# Native `person.adday` partner-breakthrough events 103/104

Date: 2026-11-06

## Bounded behavior

The current prototype models the rare same-sex partner-breakup branch in `createNativeAddayPet` when all required relationship and master inputs are known:

- The common prefix removes one matching source ID from the partner's `friends` list and one matching partner ID from the source's `refriends` list, matching one `List<T>.Remove` call on each side.
- The common prefix clears both `partnerId` values and marks both records changed.
- The breakup roll routes values below float32 `0.3` to event 104 and the remaining values to event 103.
- Only the event-104 fall-through evaluates and applies `setfriends0`; event 103 does not inspect that event-104-only first-friend input.
- For either event, the personal-history recipient order is partner then source, with the sect-history append between those writes.
- Missing common relationship inputs stop before mutation. Missing event-104-only inputs stop after the verified common prefix and report `relationshipPrefixApplied: true`.

The native source of record is the hash-pinned `person.adday` ISIL in `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` (SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`). The raw branch around `0x00B1BE9C` routes to the event-103 branch at `0x00B1EAB0`; event 104 follows the branch and calls `setfriends0`. The companion-history formatter analysis pins the target build and confirms event-103/104 personal history recipients and payload segments.

## Current-tree verification

Command:

```sh
node --test --test-name-pattern='rare partner breakthrough applies event|event 103 does not require' test/native-adday-pet-creation.test.mjs
```

Result: 3 passed, 0 failed, 22 skipped. The selected tests cover event 103, event 104, and the event-103 missing event-104-only input regression. `node --check src/game.mjs` and `node --check test/native-adday-pet-creation.test.mjs` also passed.

## Remaining limits

This closes only the modeled event-103/104 relationship prefix and history-writer subpath. It does not prove whole-`adday` Unity RNG state/call-order parity, controlled original-app output, complete growth/breakthrough behavior, or overall gameplay equivalence. The original app was not launched in this verification.
