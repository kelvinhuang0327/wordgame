# Native person Dictionary insertion chronology

Date: 2026-11-11 (Asia/Taipei)

## Scope

This increment records the current prototype change affecting replica-matrix rows 20, 21, and 27.

- Native `persons0` candidate enumeration depends on `Dictionary<Int32, person>` backing-slot order. Sparse-load repair may create a placeholder and then rekey it, so physical roster array order alone is insufficient.
- The import metadata now carries `nativePostLoadCreatedPersonIds`. The model records actual post-load creation chronology at the modeled append sites, reconstructs the supported dictionary order from the imported prefix and tracked IDs, and requires the tracker and current roster ID sets to agree.
- Missing, malformed, unknown-route, untracked-insertion, or roster-drift state fails closed. Event 55, event 65, and event 70 scans use the shared projection only when its order provenance is valid.
- Regression coverage includes sparse repaired IDs whose physical roster tail order differs from insertion order, event 71 child insertion, deferred auto-recruitment insertion across local save/reload, and the event 65 candidate scan.

## Verification

- Command: `node --test test/native-save-import.test.mjs test/game-event71.test.mjs test/native-event65-expiry.test.mjs test/native-autorecruitment.test.mjs`
- Result: 111 passed, 0 failed, 0 skipped; Node test runner exit code 0.
- The latest full suite recorded in `research/evidence/validation.json` is 1039/1039 at 2026-11-10 23:54 Asia/Taipei. It predates this insertion-chronology change; the full suite was not rerun in this increment.
- Current source hashes:
  - `src/game.mjs`: `a10d836be51c4ae921f687c5ee6a5782d2236e88632322c6b940410f217ca0c5`
  - `src/native-save-import.mjs`: `19e5e295d746c9aacef3d4d8b77238942803a09267e0c1b4bb3d3cb4622e91e2`
  - `test/native-save-import.test.mjs`: `b7ee3cf8fcaa10f9372eb6f51c242901e893154bedcff6321a3a1be7b7bed512`
  - `test/game-event71.test.mjs`: `f58e8b64fe2993171d211c27347ff12bd02dd7b25682d6732f284db1c43da78a`
  - `test/native-event65-expiry.test.mjs`: `0c6e3d5d0b1331b2c7b0b41211b15ff6dfbab178c039bb8444a0f59f511fb704`
  - `test/native-autorecruitment.test.mjs`: `594b50a38f9ab474b2b55b3f8d62a8646c79a483a992b19195a70de4b6db3cb1`

## Remaining limits

- This proves only the modeled all-live import and exact sparse-repair paths. Non-live inputs, arbitrary in-session `Dictionary` removals/reinsertions, and all nonlocal creation sources remain unresolved.
- Unity global RNG state and cross-system draw order remain unresolved.
- No controlled original-app replay, generated `.sa` reload, or rendered-history comparison was performed.
- Rows 20, 21, and 27 remain partial; this does not establish overall gameplay equivalence.
