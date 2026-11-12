# Native auto-recruitment RNG input validation

Date: 2026-11-06

## Evidence and finding

The hash-pinned build 1.368 `person.adday` route in `research/evidence/native-autorecruitment-analysis.json` establishes the strict spawn and population gates, then creator type/profile, age, family/tag gates, optional equipment creation, `_level_s`, the event-51/event-164 branch, and the revenge-target scan. The prototype already rejected malformed values at the first two gates and creator tag selection, but later `Random.value` reads used `Number(rng())`; float and integer `Range` results in the same route could fail after equipment records had been appended.

## Change

`createNativeAutoRecruitment` now validates every value and range result used by its mapped creator route before float32 conversion or branch selection. Invalid inputs return `unknown-rng` with the stage and draw count. If a malformed draw occurs after equipment generation starts, the route restores the original equipment array and next equipment ID; it does not leave generated equipment or enqueue a prompt.

The RNG stream itself, the fields outside this mapped creator slice, and unrelated event producers remain partial. The function preserves the existing successful draw order and event callbacks.

## Verification

- `node --test --test-reporter=spec test/native-autorecruitment.test.mjs`: 15 passed, 0 failed.
- Regressions reject five malformed sample shapes across eight post-gate draw stages, verify float/integer range-provider validation, and confirm no partial person, equipment, ID, or prompt mutation.
- `node --check src/game.mjs` and `node --check test/native-autorecruitment.test.mjs`: passed.
- `npm test`: 974 passed, 0 failed, 0 skipped.

## Remaining limits

This closes only malformed RNG handling for the modeled auto-recruitment path. Whole-adday Unity RNG state/call-order parity, all `root.creatperson` fields, event-81/113 producers, exact native dictionary enumeration, and controlled original-app prompt/callback comparison remain unresolved. Matrix row 19 remains partial.
