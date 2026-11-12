# Native breakthrough guard for missing `_fu`

## Scope

This addresses one input-safety gap in replica-matrix row 3, “Growth and breakthrough.” It does not close the row.

## Evidence and previous behavior

The hash-pinned native `dns.cctor` initializes `dns.fueffect` to `-1`, and `person.cday` reads that field when it builds `_lvupdrate`. The static multiplier is therefore known; the unresolved part is whether the app mutates it at runtime. Native-save import already marks an omitted optional `_fu` as unknown (`nativeFuKnown: false`). Before this change, the death-rate calculator treated the absent `_fu` as zero and returned a numeric rate, which the native breakthrough path could use to decide whether a person died.

## Change

`calculateNativeBreakthroughDeathRate` now returns `unknown-native-breakthrough-death-rate-inputs` with reason `fu` when import explicitly marks `_fu` unknown, or when a supposedly known value is missing. Native `attemptBreakthrough` consequently stops before changing the person. Records without a certainty marker keep the existing estimated fallback for local prototype play; that result remains marked estimated and records `nativeFuKnown: false`. The non-native path can also explicitly request that estimate.

## Verification

- `node --check src/game.mjs` and `node --check test/game.test.mjs`: passed.
- Focused game regressions for the death-rate formula, missing `_fu` guard, lethal branch ordering, tag-12/guest paths, and native failed-level-up cases: 10/10 passed.
- Focused archive, native-save import, and partner-breakthrough integration regressions: 4/4 passed, including an older live-person record without `_fu`.

## Remaining gaps

The shipped app’s runtime mutation of `dns.fueffect` has not been ruled out. Other incomplete death-rate inputs and full death/history/relationship side effects, Unity RNG parity, and controlled original-app replay remain unresolved. Row 3 remains `PARTIAL_MODELED`.
