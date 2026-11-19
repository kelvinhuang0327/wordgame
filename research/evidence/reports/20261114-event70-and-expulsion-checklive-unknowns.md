# Event 70 and expulsion ordered checklive unknowns

Date: 2026-11-14 (Asia/Taipei)

## Native evidence

The build 1.368 `person.leaveevent` event-70 loop enumerates its `persons0` candidates in the supported dictionary slot order. In the pinned `person.txt` listing, `person.leaveevent` calls `root.checklive` at `0x00B47BC4`; a false result branches back to the candidate scan at `0x00B479DC`. Candidate level comparison follows at `0x00B47C54`, and the 30% draw follows at `0x00B47D0C`. The dictionary scan order and its supported local reconstruction are recorded in `research/evidence/native-event70-candidate-iteration-analysis.json`.

The same pinned listing records `root.checklive` for exile relationship candidates at `0x00B49E88` (child), `0x00B49F8C` (apprentice), and `0x00B4A084` (reciprocal friend). These are ordered paths in `person.exile`; a result for one candidate affects the temporary relationship deduplication path and the eligibility of later writes.

## Repairs

- Event 70 now uses `nativeCheckLiveWithKnownPrefix`. An unknown lifecycle flag stops the candidate scan before later random draws. The result reports the candidate and unresolved field while preserving earlier candidate rolls and a known flying-person `set_live(false)` side effect.
- Expulsion child, apprentice, and reciprocal-friend scans now stop at the first unknown lifecycle field. `expelDisciple` keeps the already-applied deterministic expulsion prefix and completed relationship effects, reports `partial-unknown-native-inputs`, and skips later relationship, event, family, and guest branches.

## Verification and limits

- `test/game-event71.test.mjs` event-70 selection: 8 passed, 0 failed, 21 skipped.
- `test/game.test.mjs` unknown-checklive expulsion regression: 1 passed, 0 failed, 574 skipped.
- Source syntax checks and `git diff --check`: PASS.
- Full suite and controlled original-app replay were not run; the original app is unavailable.

These repairs cover only the locally mapped candidate scans. Native `persons0` order remains conditional on the exact import/repair history, Unity RNG parity remains unverified, and original-app behavior is unobserved. Matrix rows 14 and 20 remain `PARTIAL_MODELED`.
