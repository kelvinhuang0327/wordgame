# Native event 34 raw RNG validation

Date: 2026-11-09

## Finding

The hash-pinned event-34 analysis maps two candidate-selection draws: the nonempty `refriends` path uses Unity float `Random.Range(0, count - 0.01)` and truncates the result; the `persons0` fallback uses a strict `Random.value < 0.1` gate. Before this change, the prototype accepted coercible values on both paths: a `rangeFloat` result of the string `"0"` could select a refriend, and a raw string `"0"` could pass the fallback chance gate and create a relationship proposal.

## Change

- The nonempty-refriends route now uses the shared native float-range reader. Missing, thrown, nonnumeric, nonfinite, or out-of-range results stop selection as `unknown-inputs` before selecting a candidate.
- The `persons0` fallback now validates each raw `Random.value` before float32 conversion. An invalid draw stops candidate enumeration and reports the raw value and reason.
- The verified event-34 cleanup that precedes these candidate routes remains applied. Invalid selection does not queue a proposal or set the participants' `onevent` flags.

## Verification

- Both new regressions failed before the fix: each malformed `"0"` was accepted and produced `proposal-pending`.
- Event-34 focused regressions: 12 passed, 0 failed, 400 unrelated tests skipped. This includes both malformed-input routes, successful refriend selection, the `persons0` filters, partner-field separation, and cleanup behavior.
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: passed.
- The existing hash-pinned event-34 native mapping remains in `research/evidence/native-legacy-creation-analysis.json`; the static analyzer was not rerun because this change does not alter native-source evidence.

## Remaining limits

This closes malformed-input handling for the two modeled event-34 candidate draws. Unity's process seed, complete cross-system draw order, persons0 dictionary enumeration parity, controlled original-app event-34 replay, prompt rendering parity, and overall gameplay equivalence remain unverified. Matrix row 13 remains `PARTIAL_MODELED`.
