# W6 equipment output status

## Scope

Replica matrix row 10, imported-save `root.cwtime(6)` settlement. This increment fixes uncertainty reporting; it does not claim native W6 output equivalence.

## Native evidence

The pinned build 1.368/4 analysis at `research/evidence/native-work-equipment-creation-analysis.json` maps the W6 completion call to `root.createquip(level, work6tar{slot}p0, -1)`, the native maker key, category-scoped ID allocation, stock ownership, equipment-panel refresh, and event-11 payload. The pinned `createquip` RNG analysis records eight direct Random call sites and leaves transitive RNG consumption and end-to-end parity unresolved. Follow-up static analyses now recover the `root.cttypes` constructor values/category indexing/truncation (`research/evidence/native-createquip-cttypes-analysis.json`) and the `equip.get_name`/`equip.initname` name template and suffix-index calls (`research/evidence/native-equip-get-name-analysis.json`). Scene-load replacement of `cttypes` remains unresolved (`research/evidence/native-createquip-cttypes-load-analysis.json`).

## Change

`applyNativeCwtime` now distinguishes a successfully generated prototype estimate from a failed or RNG-unknown output. A completed slot still resets its known progress and counts as complete; if the equipment generator returns `unknown-rng`, the slot reports that status and reason, marks no estimate as generated, and creates no equipment. The xun notice describes generated W6 category/effect/name data as estimated, or reports an unknown RNG result without inventing an item.

## Verification

- Focused `test/game.test.mjs` selection: existing W6 maker/ID/event-11 test and new completed-progress/unknown-output test passed.
- Focused `test/ui.test.mjs` W6 estimate notice test passed.
- `node --check` passed for `src/game.mjs`, `src/main.mjs`, `test/game.test.mjs`, and `test/ui.test.mjs`.
- `python3 scripts/analyze_native_createquip_rng.py` passed against the pinned binary and Cpp2IL inputs after its prototype source pins were refreshed to the current game/test files. It verified 667 instructions, eight direct RNG sites, six prototype comparisons, and four test assertions.
- The full suite and controlled original-app W6 replay were not run in this increment.

## Remaining gap

Concrete W6 category/subtype/effect/condition/name output, original Unity RNG state and cross-system call order, any scene-load override of `root.cttypes`, wall-clock settlement timing, visible inventory conversion, and original-app save/reload behavior remain unresolved. The static name format and constructor-default subtype domain are recovered; the generated sample still depends on Unity RNG and the effective `cttypes` value. Row 10 remains partial.
