# Native adday reciprocal-refriend body

Date: 2026-11-18 (Asia/Taipei)

## Finding

On the hash-pinned build 1.368.4 `person.adday` path, a reciprocal refriend that passes `root.checklive` or `root.checkguestlive` enters `0x00B16190`. The body first skips to `0x00B16244` when the selected person is the source itself. Otherwise it resolves the candidate, compares sex, and takes the family/tag relationship branches before writing personal and sect histories.

- Same-sex pairs skip the relationship mutation and proceed to the history tail.
- For a family-7 candidate, tag 13 calls `candidate.setfriends(source)`. Without tag 13, the code checks the candidate friend count and then `candidate.partner` before that same setter.
- For a non-family-7 candidate, tag 13 skips the source-side branch. Otherwise, an empty source friend list and `source.partner == -1` reach a strict `Random.value < float32(0.1)` gate; a hit calls `source.setfriends0(candidate)`.
- If `candidate.onevent` is false, the candidate receives personal event 66 with payload `[66, -1, sourceId]`. The source then always receives personal event 65 `[65, -1, candidateId]`, followed by sect event 65 `[65, sourceId, -1, candidateId]`.
- `person.addhistory` replaces the first input value with the current root year. Candidate event 66 therefore precedes source event 65 in the shared personal-history sequence.

## Prototype change

The rare-refriend continuation now models the known relationship gates and direction, the 10% setfriends0 roll, onevent-gated event 66, and the two event-65 writers. Unknown source fields remain explicit in the result while the independent, statically unconditional history writes are preserved. Event 66 is retained as the confirmed raw native row shape in the archive adapter and exporter; its localized formatter is still unmapped.

The model stops at the next adday continuation, `0x00B16244`. It does not claim complete seasonal RNG order or original-app equivalence.

The self-candidate branch enters `0x00B16244` and unconditionally calls the same-build `UnityEngine.Random.value` getter at `0x00B1624C`. The prototype now consumes and reports that first continuation sample, increments the known draw count by one, and still stops before deciding the following comparison or any later effects. The next instructions combine `_level_l` with the unmapped stack value at `+0x0C` to form the divisor; that branch and the remainder of the continuation stay unresolved.

## Evidence

- Target: build 1.368.4 UnityFramework, SHA-256 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.
- Same-build `person.adday` ISIL: `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`, SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- `0x00B16190–0x00B16240` pins candidate lookup, sex/family/tag 13 gates, and the first `setfriends` call.
- `0x00B16FD8–0x00B17008` pins the non-family-7 tag 13 gate and candidate-to-source `setfriends` call.
- `0x00B17428–0x00B1749C` pins family-7 friend-count/partner checks and the non-family-7 10% `setfriends0` gate.
- `0x00B174A0–0x00B175C4` pins candidate event 66, source event 65, and sect event 65 payload fields and writer order.
- `0x00B16188–0x00B16270` pins the self-candidate branch to `0x00B16244`, its first `Random.value` call at `0x00B1624C`, and the subsequent unresolved stack-value comparison.
- `person.addhistory` at `0x00B452A4` reads the root year before copying the personal-history input.

## Verification and limits

- `test/native-adday-partner-breakthrough.test.mjs`: 14 passed, 0 failed.
- Focused event-179/rare-refriend and event-66 adapter/export regressions across `test/game.test.mjs` and `test/native-archive-view.test.mjs`: 3 passed, 0 failed.
- The self-candidate continuation regression in `test/game.test.mjs`: 1 passed, 588 filtered; it verifies the fifth draw is consumed and no unresolved tail history is invented.
- `test/native-adday-partner-breakthrough.test.mjs`: 14 passed, 0 failed.
- `node --check` on the two changed source files and two test files passed; scoped `git diff --check` passed.
- The full suite and controlled build 1.368 runtime replay were not run. The body at `0x00B16190` is modeled through its history writers, but the later `0x00B16244` continuation, whole-tick Unity RNG parity, event-66 localized rendering, and original-app behavior remain unresolved. Row 13 and the 27-row objective remain partial.
