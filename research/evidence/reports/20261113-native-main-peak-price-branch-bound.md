# Native main-peak price branch for build 1.368.4

Date: 2026-11-13 (Asia/Taipei)

## Finding

The shipped `root.<showcrect1>b__8` callback calls `dns.housecost(10)` as a build-path selector, compares that result with 299, and takes the alternate branch only when the fixed result is at most 299. The literal 10 and comparison are hash-pinned at callback addresses `0xBECA98`–`0xBECAB0`; the callback byte-slice SHA-256 is `93128bd577b59bb7d04774168707aff1931ec0adb9115f749a33f856371fc87a`.

The same-build `dns.housecost` body clamps non-negative input to 100, starts at 50, and applies the `×1.4` truncating recurrence `level + 1` times. Its bytes are pinned to SHA-256 `70cee1678cdbd97d5a2cbc60014f9f34a38e59cb01e2686d8d3074d9f83a31e4`; therefore `housecost(10) = 2000`, so the alternate branch is unreachable in build 1.368.4 regardless of the current `work0lv`.

The selected callback branch reads the current `work0lv`, checks `root.get_money() >= housecost(work0lv)`, and on success debits that amount, increments the key, then refreshes `showhouselv(0)`. `upgradeNativeMainPeak` already models that selected branch. The alternate branch's behavior is not needed to reproduce this build and remains a cross-build question.

## Verification

- `python3 -B scripts/analyze_native_main_peak_upgrade.py`: existing hash-pinned analysis records the exact comparison, `housecost(10)=2000`, and the selected money branch.
- `node --test --test-name-pattern='native housecost and main-peak upgrade match the funded root callback' test/game.test.mjs`: PASS, 1/1; remaining tests filtered.
- No source implementation change was needed for this branch classification. Original-app click/reload parity remains unverified.

## Scope

This closes the apparent low-price-branch gap for build 1.368.4 only. Other build variants and original-app replay remain outside the available evidence. Work and economy row 10 remains `PARTIAL_MODELED`.
