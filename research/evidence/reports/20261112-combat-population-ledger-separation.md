# Combat reward and population ledger separation

Date: 2026-11-12

## Finding

The hash-pinned `root.ccrect0` settlement dispatch maps `fightreward` resource ID 1 to the native float key `people`. The complete pinned string-literal inventory for `ccrect0` contains no `peoples` population key. The separate `dns.peoples` cap table and `root.ctoday` `ints.peoples` aggregate are already pinned by `native-population-capacity-analysis.json`; `ints.waimen` is a separate capacity value. None of these integer values is the ID-1 reward balance.

## Change

The combat settlement analyzer now cross-checks the hash-pinned population-capacity analysis, emits this separation explicitly, and fails if a `peoples` literal appears in the pinned `ccrect0` literal inventory. The six-xun integration regression starts both combat and no-combat controls with the same native population and outer-capacity values, then confirms settlement adds no combat-specific delta to either integer while the `people` float reward is credited.

The native population-cap formula is independently mapped and modeled. This test does not establish whether an indirect or runtime-only combat-reward interaction exists in the original app.

## Verification

- `python3 -B scripts/analyze_native_population_capacity.py`: PASS.
- `python3 -B scripts/analyze_native_combat_settlement.py`: PASS.
- Focused population-capacity, combat-analysis-boundary, and six-xun integration tests: 3 passed, 453 skipped, 0 failed.

## Remaining limits

Any indirect/runtime-only effect of the ID-1 reward on the separately mapped population aggregate, battle-animation actor selection, Unity RNG parity, and controlled original-app comparison remain unresolved. Combat remains partial.
