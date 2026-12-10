# Event 63 ordered clearfriends prefix

Date: 2026-11-12 (Asia/Taipei)

## Finding

The event-63 handler calls `person.clearfriends` before it checks tag 13, reads the cleaned `friends[0]`, or enters the formation incident gates. The shared cleanup visits each friend in list order, performs the dictionary lookup, then applies that entry's gates and any removal before proceeding. A missing later key therefore follows earlier removals.

The prototype previously preflighted every friend reference before cleanup. When a later ID was missing from the local roster projection, that preflight suppressed cleanup already performed by the native handler.

## Repair

Event 63 now calls the ordered cleanup directly. It preserves known removals, stops at the first unresolved entry, and returns before candidate selection or formation RNG. `advanceSeason` includes that state in `nativeGuestUnresolvedEventExpirations` with the completed cleanup count and missing ID.

## Evidence

- `research/evidence/native-defense-guest-event-disassembly.txt`, SHA-256 `b70d6efa979f320fcba0f4394d2bda3635dd716253bc272fcf64bf6b110dcb2e`: the event-63 handler entry calls `person.clearfriends` at `0x00B10590` before its tag, friends-list, candidate, and formation gates.
- `research/evidence/native-defense-incident-callpaths.txt`, SHA-256 `5ab51e6553345864a50aa8a05513b1aed3403f7d24c26f225afbffbfb3fd255a`: recovered `friends[0]` selection and event-63 check path.
- `research/evidence/native-defense-formation-analysis.json`, SHA-256 `85ccd60fe95de7acfa79b53b78e7e22d9727e483905c403ba0294a0bd70a0699`: `clearfriends` filter conditions and native field mappings.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: same-build `person.clearfriends` body and per-entry removal order.
- `test/game.test.mjs`: event-63 regression confirms a dead first friend is removed before a later missing key, the incident stays unresolved, and no event-63/64 history or defense change is produced.

## Verification and limits

- Focused event-63 tests: **3 passed**.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Original-app event replay and complete behavioral equivalence remain unverified; later event-64 fallout and RNG parity stay partial.
