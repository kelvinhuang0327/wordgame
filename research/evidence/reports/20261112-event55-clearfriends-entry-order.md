# Event 55 clearfriends entry order

Date: 2026-11-12 (Asia/Taipei)

## Finding

The hash-pinned `person.adday` event-55 handler begins at `0x00B0F8E8` with a call to `person.clearfriends` (`0x00B0F8F0`). It reads the friend-list count only afterward. An empty list branches to the persons0 fallback before tag 13 is checked; the nonempty-list path checks tag 13 before choosing the friend index.

The prototype previously required actor family, parent, level, tags, and an RNG function before cleanup. This could suppress a known cleanup prefix. It also read tag 13 on the empty-list fallback, although the pinned native branch skips that read.

## Repair

Event 55 now runs ordered `clearfriends` before actor-state and RNG gates. It preserves cleanup removals before a later unresolved reference, reports `unknown-inputs` when no cleanup entry was applied and `partial-known-prefix` when one or more were applied, and checks source tag 13 only for a nonempty cleaned friend list. Missing RNG is reported at the first required draw; level, parent, and family checks are deferred to their corresponding model use sites so known cleanup and selection effects are not preempted.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: event-55 entry instructions `0x00B0F8E8`–`0x00B0F940` call `clearfriends`, read `friends.Count`, and branch on an empty list before the tag-13 contains check.
- `research/evidence/native-guest-event55-expiry-analysis.json`, SHA-256 `a97d95724e85bea29eaa1aab041aa83c3978ad41a7c5feb1fa6c90ddd896ccd7`: pins the event-55 selection branches, including the empty-list fallback before tag 13.
- `test/game.test.mjs`: event-55 regressions cover cleanup before unknown actor family and a later missing key, cleanup before unavailable RNG, and the empty-list fallback without actor-tag prevalidation.

## Verification and limits

- `node --test --test-reporter=tap --test-name-pattern='event 55' test/game.test.mjs`: **12 passed**, 463 unrelated cases filtered.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Controlled original-app event-55 replay remains unavailable; row 21 and overall gameplay parity remain partial.
