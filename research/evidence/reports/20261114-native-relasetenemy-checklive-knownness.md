# Native `relasetenemy` checklive knownness boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

The build 1.368 `person.relasetenemy(int)` method visits relatives in this order: master, father, mother, partner, apprentices, then children. For each candidate it calls `root.checklive(candidateId)` before comparing the candidate ID with the passed ID. A live candidate then has the passed ID removed once from its enemy list and is marked changed. The pinned analysis is in `research/evidence/native-person-relasetenemy-analysis.json`.

The prototype previously used the boolean `nativeCheckLive` result. That collapsed an unresolved lifecycle flag into an ineligible result, allowing the ordered traversal to continue and mutate later relatives without evidence that native execution would do so.

## Repair

`applyNativeRelasetenemy` now uses `nativeCheckLiveWithKnownPrefix`. A known ineligible candidate is skipped; an unresolved lifecycle field records the person and field, then stops the ordered walk before later relatives are changed. The result exposes `partial-unknown-native-checklive` and `stoppedAtUnknownEligibility`. Known enemy-list behavior remains ordered: a known non-null but incomplete list marks that relative changed and continues; a known-null list stops.

The partner-breakthrough test fixture covers the unknown `fly` flag boundary and asserts that later relatives remain untouched. Existing fixtures cover known traversal, a known non-null unknown enemy list, and a known-null enemy-list stop.

## Verification and limits

- Focused `test/native-adday-partner-breakthrough.test.mjs` selection: 5 passed, 0 failed, 8 skipped.
- Focused death and relationship selection in `test/game.test.mjs`: 21 passed, 0 failed, 553 skipped.
- `node --check` for the changed source and test files plus `git diff --check`: PASS.
- Full suite and controlled original-app replay were not run; the original app is unavailable.

This closes only the local known-prefix handling for the mapped cleanup method. Candidate-list completeness, global RNG/runtime parity, and original-app output remain unresolved; matrix row 13 stays `PARTIAL_MODELED`.
