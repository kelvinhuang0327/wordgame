# Native cday fee fails closed when imported `_job` is missing

## Finding

The hash-pinned `root.ctoday` analysis maps the native money branch to `_job` and `_level_l`: jobs above zero clear `nomoney` without a fee; other jobs use `dns.lv_money[_level_l]` and pay only when the balance is strictly greater than that fee.

Native import preserves each source person row in `nativeImportedRecord`. When `_job` was missing, the importer still supplied the prototype display fallback `job: "cultivate"`. `applyNativeCdayMoneyMaintenance` treated that label as proof of native job code `0`. A local reproduction with a 100-stone native balance reported a 1-stone payment at the direct call and another 1-stone fallback during the xun.

## Change

- If an imported row has no integer `_job`, cday money maintenance now returns `unknown-native-job` and leaves the balance alone.
- If the local `nativeJob` projection is absent but the preserved imported row contains an integer `_job`, the helper uses that source value.
- The one-stone fallback remains limited to prototype-only games without native import metadata, native save maps, or a native float ledger.

The row remains partial: native runtime/save-reload comparison, wall-clock cadence, and the other work/economy paths still need evidence.

## Verification

- Focused `test/game.test.mjs` run: 3 passed, 0 failed. The regressions cover the imported missing-job case, exact `lv_money` behavior, and guest cday payment.
- `python3 scripts/analyze_native_ctoday_money_maintenance.py`: passed; hash-pinned branch and fee values unchanged.
- `node --check src/game.mjs` and `git diff --check`: passed.
