# Native equipment condition RNG guard

Date: 2026-11-10 (Asia/Taipei)

## Scope

Replica-matrix rows 7 (Equipment) and 10 (Work and economy), specifically the native `root.createquip` condition vector generation.

## Finding

`generateNativeEquipmentConditionC1` converted the injected `Random.value` with `Math.fround` before validating it. JavaScript coerces `null` to `0`, so an invalid source could create a fabricated high-quality condition vector. The float-range result used to select the ordinary condition slot also bypassed the shared range validator.

## Change

- Validate the raw quality sample as a finite Unity `Random.value` in `[0, 1]` before float32 use.
- Validate the condition-slot `Random.Range(float,float)` result before selecting a slot.
- Preserve the underlying `NativeUnityRandomInputError` detail when guarded RNG adapters reject an input, so callers report the actual invalid-value/range reason.
- `craftEquipment` already catches this typed error before charging recipe materials or inserting the equipment record; regressions now verify both protections.

## Verification

- Focused condition-generation and crafting checks: 2 passed, 0 failed (428 filtered by name).
- `npm test`: 1027 passed, 0 failed, 0 skipped; 9.95 seconds.
- Source SHA-256 at this repair checkpoint: `src/game.mjs` `cc79b064dd34e7d1c532091d72955cb8af47ba6af22429c0909072a0efbf1eec`.
- Test SHA-256 at this repair checkpoint: `test/game.test.mjs` `a7ac7141eea2fb4fc8761565beb333aa5264c276f698d15034032e5cc3952066`.
- A later breakthrough RNG repair changed both files; the current hashes and refreshed createquip analyzer pin are recorded in the subsequent row-3 supplement and `native-createquip-rng-analysis.json`.

## Remaining limits

This closes the invalid-input coercion path in the prototype equipment condition generator. It does not verify native condition outputs against a controlled original-app replay, and rows 7 and 10 remain partial. The current environment has no running original-app process, and `xcrun simctl` is unavailable.
