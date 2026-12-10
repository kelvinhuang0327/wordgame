# Event 65 clearfriends missing-key prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-65 `person.adday` handler calls `person.clearfriends(source)` at `0x00B10798` before its primary-friend and `persons0` fallback routes. `clearfriends` looks up each friend ID in `dns.persons` before evaluating that entry. It immediately removes dead, self, or same-sex entries from the source list, then retries the shifted index. If a later ID is missing, native `Dictionary.get_Item` fails after that cleanup prefix.

The event-65 prototype previously validated the full friend list before cleanup, so a missing later ID prevented known earlier removals.

## Repair

Event 65 now uses the ordered clearfriends helper. It preserves completed removals and returns an unresolved cleanup prefix if the next key is missing in an incomplete projection. Selection and history logic stop at that lookup. The same helper throws a locally tagged native missing-key type only when complete dictionary provenance proves the key is absent.

## Evidence

- `research/evidence/native-guest-event65-expiry-analysis.json`, SHA-256 `70866f920b65ae91ee4ab07dbdf168d4bbeda49c8c31bd88545efdd09de39c58`: event-65 handler at `0x00B10790` calls `clearfriends` at `0x00B10798` before either selection route.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: ordered clearfriends loop, per-entry dictionary lookup, direct removal, and same-index retry.
- ``.research-cache/cpp2il-isil/IsilDump/mscorlib/System/Collections/Generic/Dictionary`2.txt``, SHA-256 `9bacfa19885eb07f95bae3563fbe85623aff0b4c0bc59101209b9007535ddaeb`.

## Verification and limits

- `node --test --test-reporter=tap test/native-event65-expiry.test.mjs`: **14 passed**, including the later-missing-key prefix case and first-entry missing-key case.
- `node --check src/game.mjs`, `node --check test/native-event65-expiry.test.mjs`, and `git diff --check`: **PASS**.
- Controlled original-app replay was unavailable; row 27 remains partial.
