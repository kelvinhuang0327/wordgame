# Event 56 clearenemy and actor-field read order

Date: 2026-11-12 (Asia/Taipei)

## Finding

The pinned event-56 handler starts by calling `person.clearenemy` at `0x00B0FBD8`, then reads the enemy-list count. An empty cleaned list branches to the shared guest-event tail. With enemies remaining, it draws and selects an enemy before the candidate live/level gates. The actor level is used at that selected-target gate; actor family is used later for the rescue-history payload or, after rescuer search, for the family-specific compensation gate and history.

The prototype previously required actor family, actor level, and an RNG function before `clearenemy`. That could suppress ordered enemy cleanup. It also treated a missing actor family at the shared tail as a known non-family-7 result because the follow-up helper compared `fami !== 7` before checking whether the value was known.

## Repair

Event 56 now clears enemies before checking actor family, actor level, or RNG availability. It requests enemy-selection RNG only if the cleaned enemy list is nonempty, checks actor level after the selected enemy gates, and checks actor family after rescue selection at the history or compensation access point. `scheduleNativeGuestExpiryFollowup` returns `unknown-family` for a missing family field, so the empty-list tail stays unresolved after any completed cleanup.

## Evidence

- `research/evidence/native-guest-event56-expiry-disassembly.txt`, SHA-256 `bf008b282a2e91531a2c91dcf286ec64534eb1ff761a03710f4a6c80a39f01a9`: handler begins with `clearenemy` then reads the enemy list and selects before family-dependent effect branches.
- `research/evidence/native-guest-event56-expiry-analysis.json`, SHA-256 `bbebeed106508d9044cc7cffccd6976b38bd7b61a046e527360139c6c0082f5f`: pins the candidate level gate, rescuer scan, family 4–6 compensation gate, and shared tail.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: event-56 entry at `0x00B0FBD0` calls `clearenemy` before reading source event fields.
- `test/game.test.mjs`: regressions cover cleanup before missing enemy and unknown actor family/level, empty-list cleanup before unknown-family tail, and enemy/rescuer draws before the family read.

## Verification and limits

- `node --test --test-reporter=tap --test-name-pattern='event 56' test/game.test.mjs`: **19 passed**, 459 unrelated cases filtered.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Controlled original-app event-56 replay remains unavailable; row 22 and overall gameplay parity remain partial.
