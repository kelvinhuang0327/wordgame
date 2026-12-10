# Native adday 1/360000 refriend prefix

Date: 2026-11-17 (Asia/Taipei)

## Finding

When the ordinary `person.adday` event-179 path reaches `0x00B14110`, the next
known operation samples `UnityEngine.Random.value` and continues only when the
float32 sample is strictly below float32 `1/360000`. A miss branches to
`0x00B16244`. A hit then checks
`(dns.rejobt(person._job) | 2) == 2`; the mapped `rejobt` values accepted here
are 0 and 2. A job-gate miss also reaches `0x00B16244`.

After the job gate, the method selects from `person.refriends` at `+0x148` via
`Random.Range(0, float32(float32(count) + 1.0f - 0.01f))`, truncates toward
zero, and branches to `0x00B1509C` when the index is outside the list. For an
in-range ID it resolves the person and checks whether that candidate's
`friends` list contains the current person ID. If it does not, native
`List<int>.Remove(candidateId)` removes the first matching value from the
source refriends list; the local value is then set to -1. Both reciprocal and
non-reciprocal paths next reach the `root.checklive` call at `0x00B14264`.

`0x00B16244` is not an epilogue. Its next block loads the current person's
field at `+0xD8`, calls `Random.value`, loads `0xE10`, then executes
`MADD W8, W20, W8, W9` to form the denominator. The gate miss branches to
`0x00B163CC`, where more adday processing begins. The mapped event-91/92 body
at `0x00B216C0` therefore cannot be assumed to follow a miss at
`0x00B16244`.

## Prototype change

The event-179 gift resolver now follows this prefix only when its preceding
gates establish the `0x00B14110` continuation and both `fallin` calls have
known RNG outcomes. It models the rare gate, normalized-job gate, refriends
index draw, person lookup, reciprocal-friend check, and the non-reciprocal
`List.Remove(candidateId)` side effect. It then applies the pinned
`checklive`/`checkguestlive` predicates when their lifecycle inputs are known:
both false continue to `0x00B16244`, while either true reaches the unresolved
branch at `0x00B16190`. Unknown lifecycle fields stop at the corresponding
callsite. Later adday RNG order remains incomplete.

## Evidence

- Target: build 1.368.4 UnityFramework, SHA-256
  `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.
- `research/evidence/native-legacy-creation-analysis.json` records the
  `0x00B14114` threshold, normalized-job predicate, `refriends` source,
  candidate reciprocity check at `0x00B14210`, and the continuation gates.
- The same-build `person.adday` ISIL is in
  `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`.
  `person.cs` declares `refriends` at `+0x148` and `friends` at `+0x140`.
- `native-person-tag-generation-analysis.json` maps `0x00D04348` to
  `List<T>.Remove(T item)` and distinguishes `RemoveAt(int)` at
  `0x00D04938`.
- The `person.adday` ISIL at `0x00B16244–0x00B16270` pins the next
  `Random.value` gate and its miss branch to `0x00B163CC`; the separate
  event-91/92 body begins at `0x00B216C0`.

## Verification and limits

- Focused tests pass: `node --test
  --test-name-pattern='adday par0 gift prefix|adday high-rate refriends'
  --test-reporter=dot test/game.test.mjs` exits 0; the matching event-179 and
  high-rate-refriends regressions both pass, including live, guest, and
  sentinel checklive routes.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and scoped
  `git diff --check` pass.
- The full suite and original-app replay were not run. Row 13 remains
  `PARTIAL_MODELED`; the body reached through `0x00B16190`, later processing
  reached through `0x00B16244`, shared RNG parity, and native-app behavior
  remain unverified.
- `test/native-adday-partner-breakthrough.test.mjs`: 14 passed, 0 failed after
  updating two season-integration expectations to stop at the unresolved
  `0x00B16244` continuation instead of asserting the later event-91/92 body.
