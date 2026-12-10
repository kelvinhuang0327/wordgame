# Native breakthrough merit upgrade routing

Date: 2026-11-14 (Asia/Taipei)

## Finding

The library's breakthrough-merit action always modified the prototype-only `meritLevels.breakthrough`, debited `resources.merit`, and set `nativeRootEffectFormulaBlocked`. The same recovered native effect is already mapped as facility `sf.gd8` (`冥思閣`, +1% breakthrough success per level), and the shared native gongde callback is implemented. Applying the prototype action to native state therefore bypassed the native gongde ledger and prevented the normal `ctoday` cache refresh.

## Repair

- When native save metadata or native save maps are present, `upgradeBreakthroughMerit` now delegates to the existing native facility upgrade for index 8 (`gd8`). It debits `sf.gongde`, increments `sf.gd8`, leaves the prototype `meritLevels` field alone, and lets the next processed xun refresh `rootEffect`.
- The library panel now reads the native gd8 level and gongde balance for native state. It disables the action when the ledger is unavailable, the balance is too low, or a previously saved local override still blocks the native effect formula.
- The shared facility status and callback now also fail closed for `gd0`–`gd10` while that old formula override is present; `gd11` remains usable because the sale-price path reads it directly and does not depend on `rootEffect`.
- Games with no native state retain the existing local prototype progression.

## Verification and limits

- Prototype merit upgrade, native gd8 upgrade/cache refresh/save round-trip, legacy-override `gd0`–`gd10` blocking, and unaffected `gd11` upgrade regressions pass.
- UI regressions verify native level/cost/balance, callback persistence, unchanged prototype fields, cache timing, insufficient-balance disabling, and legacy-override blocking in both facility panels.
- Native app replay and visual comparison remain unavailable. A save already carrying `nativeRootEffectFormulaBlocked=true` remains explicitly disabled; safely reconciling its prior local upgrade count to gd8 requires provenance the save does not retain. Replica matrix rows 3 and 17 therefore remain partial.
