# Native equipment name and subtype evidence reconciliation

## Finding

Two older summaries still described equipment subtype selection and generated names as unrecovered. Later hash-pinned build 1.368/4 analyses resolved their static mapping, so those summaries were stale. This update narrows the remaining uncertainty; it does not establish original-app output parity.

## Recovered static behavior

- `research/evidence/native-createquip-cttypes-analysis.json` maps `root.ctypes` initialization to five constructor values (`3.99f` for categories 0–3 and `5.99f` for category 4). It also pins the category selection range, indexed `cttypes` read, and float-to-Int32 truncation. The resulting constructor-default subtype indices are 0–3 for categories 0–3 and 0–5 for category 4.
- `research/evidence/native-equip-get-name-analysis.json` verifies 33 raw ARM64 instruction anchors for `equip.get_name` and `equip.initname`. It recovers the `mlevel{level}` and `equip{type}{type1}` localized prefixes, the middle-dot separator, two `Random.Range(int,int)` calls over suffix indices 0–92, and the second-suffix `soulname` write for level 6 and above. The 93 source indices contain 91 distinct strings; duplicate indices retain their native selection weight.
- `src/game.mjs` implements the recovered name template and uses the recovered category/subtype and name paths. Focused regressions in `test/game.test.mjs` cover the integer suffix ranges, level-gated `soulname`, category/subtype range and truncation, and generated names.

## Remaining gaps

- `research/evidence/native-createquip-cttypes-load-analysis.json` leaves scene-load replacement of the constructor-default array unresolved. The effective runtime subtype domain is therefore conditional on the constructor values not being replaced.
- Unity RNG state, cross-system call order, and exact concrete category/effect/condition/suffix draws remain unresolved. The recovered name template does not predict the suffixes for an actual W6 completion.
- No controlled original-app crafting or save/reload comparison was performed. W6 output and runtime parity remain partial.

## Verification

`node --test --test-name-pattern='native equipment categories and randomized effect values|equip\.initname uses two integer suffix ranges|root\.createquip uses cttypes Float Range bounds' test/game.test.mjs` passed 3/3 selected tests (513 unrelated tests filtered out). It checks the statically recovered deterministic ranges and formatting only. No source behavior changed in this evidence update, and no original-app runtime claim is made.
