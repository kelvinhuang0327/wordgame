# main-peak genuine PARTIAL 證據登記（Phase 7，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）與
Phase 6 的 event-148 登記：24 個 `genuine_partial` 中，本次選
gameplay model 類（9 項）裡其餘項目中 analyzer 與全部證據檔齊全、
且三組 SHA-256 pin 目前皆吻合的最小可驗證切口——main-peak 一項。
本文件只登記與驗證既有證據，不更改任何 status、不宣稱缺口已關閉。

| Key | PARTIAL token |
| --- | --- |
| `native_main_peak_upgrade` | `PASS_HASH_PINNED_PARTIAL_MODEL` |

## 可重跑查核

```sh
python3 scripts/verify_main_peak_partial_evidence.py          # 人讀
python3 scripts/verify_main_peak_partial_evidence.py --json   # 機器可讀
node --test test/replica-main-peak-evidence.test.mjs
node --test --test-name-pattern='native housecost and main-peak|native waimenmax uses' test/game.test.mjs test/native-overview-ledgers.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 1c66c1a）

1. **證據檔齊全**：`scripts/analyze_native_main_peak_upgrade.py` 與
   三份證據檔均存在；報告 JSON 可解析，status 仍為
   `PASS_HASH_PINNED_FUNDED_MAIN_PEAK_UPGRADE_CALLBACK`、capacity
   projection status 仍為
   `PASS_HASH_PINNED_NATIVE_WAIMENMAX_CAP_FORMULA_AND_CTODAY_ORDER`，
   且報告與 entry 均保留 `limitations` 段落（未解邊界未被靜默移除）。
2. **Hash pin 一致性（Phase 5 只驗存在，本次驗 hash）**：三組 pin
   與目前檔案 SHA-256 **完全吻合**，即目前檔案正是登記所 pin 的版本：
   - `report`（`research/evidence/native-main-peak-upgrade-analysis.json`）：
     `1411bf99…a5b`
   - `rea_evidence`（`research/evidence/native-main-peak-upgrade-rea-evidence.json`）：
     `95e754d9…c0e`
   - `capacity_rea_evidence`（`research/evidence/native-main-peak-capacity-rea-evidence.json`）：
     `f6af8577…ffb`
   驗證腳本把三組 pin 設為硬性檢查（與 Phase 6 已登記 drift 不同，
   本次無 drift）：證據檔日後再變動而未重新登記會失敗。
3. **Focused tests 補跑**：2026-12-11 重跑既有 main-peak focused
   tests：`test/game.test.mjs` 的 housecost / funded upgrade callback
   測試與 `test/native-overview-ledgers.test.mjs` 的 waimenmax
   doubled work0lv cap term 測試，2 pass / 0 fail。此結果補充
   「當時紀錄」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- 原版 App 受控對照未跑：entry 的
  `original_app_runtime_comparison` 仍為 `NOT RUN`（驗證腳本鎖定，
  實際執行後須重新登記才能更改）；U-0001 仍成立。
- 證據屬靜態 ARM64/Cpp2IL 與 focused REA/Ghidra 分析，無原版
  click replay；disk-save timing 由另行分析的 save loop 治理，
  未在此互動中觀察。
- 原版 waimenmax tooltip 列 +30/work0lv level，native `cwaimen`
  cap writer 計算 +60；此 source discrepancy 保留於 prototype UI，
  未宣稱已消解。
- REA/Ghidra 回復的 `ctoday` CFG body 非連續，call-order dominance
  主張僅及於回復 body；low-price `housecost(10) <= 299` alternate
  branch 未被此 shipped build 選中。status 維持 PARTIAL。
