# Event 61 source-enemy pass before candidate-list validation

Date: 2026-11-12 (Asia/Taipei)

## Finding

The installed 1.368 event switch maps event 61 to handler `0x00B0EE18`. The handler reads the source `enemies` list, loops over its entries, and samples Unity `Random.value` against the float32 `.9` gate before it reaches the later candidate scan. The previous model required both a complete `persons0` sequence and an RNG provider before entering this first pass. An unavailable later sequence therefore suppressed RNG draws whose order is already pinned by the handler.

## Repair

`advanceNativeGuestEvent61Expiry` now performs the known source-enemy pass before checking whether `persons0` is available. A missing candidate sequence returns `event61-persons0-unknown` with the accumulated first-pass draws. RNG availability is evaluated by the sample read at the point where the native first pass needs a draw. The candidate/reward path remains fail-closed when its inputs are unknown.

## Evidence

- `research/evidence/native-legacy-creation-analysis.json`, SHA-256 `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`: maps event 61's switch entry to `0x00B0EE18`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`: at `0x00B0EE18` the handler loads the source enemy list; `0x00B0EE54` calls Unity random, compares against the float32 `.9` value at `0x00B0EE5C–0x00B0EE64`, and returns to the enemy-list loop before the subsequent scan begins at `0x00B120E4`.
- `test/game.test.mjs`: a regression supplies an unknown `persons0` sequence and confirms the source-enemy draw is retained before the unresolved result.

## Verification and limits

- Focused event-61 game tests: **2 passed**, 481 unrelated tests filtered in the current test file.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- The native app was unavailable. Candidate selection, bounty/history branches, whole-xun Unity RNG state, and controlled runtime parity remain unresolved; replica-matrix row 4 remains partial.
