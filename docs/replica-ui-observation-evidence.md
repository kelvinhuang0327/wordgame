# UI observation genuine PARTIAL 證據登記（Phase 8，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）、
Phase 6 的 event-148 與 Phase 7 的 main-peak 登記：24 個
`genuine_partial` 中，本次選 UI / visual / 原版 runtime 類（7 項）
裡三組 repo 內證據 pin 目前皆吻合的最小可驗證切口——UI
observation 一項。本文件只登記與驗證既有證據，不更改任何
status、不宣稱缺口已關閉。

| Key | PARTIAL token |
| --- | --- |
| `native_ui_observation_20261029` | `PARTIAL_UI_COVERAGE`（另含 `MONEY_TREND_ARROW_CALLER_UNRESOLVED`） |

## 可重跑查核

```sh
python3 scripts/verify_ui_observation_partial_evidence.py          # 人讀
python3 scripts/verify_ui_observation_partial_evidence.py --json   # 機器可讀
node --test test/replica-ui-observation-evidence.test.mjs
node --test --test-name-pattern='status sidebar uses native showfloats' test/ui.test.mjs
```

## 登記結果（2026-12-11，基於 `main` a6c6b87）

1. **證據檔齊全且互相一致**：entry、analysis 與 evidence bundle
   三者 `evidence_id` 一致，analysis 的 operation、target
   version/build/architecture 與 screenshot pin 與 entry 一致，
   bundle artifacts 帶有 entry 的 main executable pin，且 entry 與
   analysis 均保留 `limitations` 段落（未解邊界未被靜默移除）。
2. **Hash pin 一致性（Phase 5 只驗存在，本次驗 hash）**：三組
   repo 內 pin 與目前檔案 SHA-256 **完全吻合**，即目前檔案正是
   登記所 pin 的版本：
   - `evidence_bundle`（`research/evidence/native-ui-observation-20261029.json`）：
     `efd60e8b…790`
   - `analysis`（`research/evidence/native-ui-observation-20261029-analysis.json`）：
     `51949255…ac`
   - `screenshot`（`research/evidence/native-ui-observation-20261029.png`，1060×773）：
     `fc159a8a…0e`
   驗證腳本把三組 pin 設為硬性檢查（與 Phase 6 已登記 drift
   不同，本次無 drift）：證據檔日後再變動而未重新登記會失敗。
   entry 的 `unityframework_sha256` 與 `main_executable_sha256`
   是原版 binary 的 pin，binary 不在本 repo，無法在此驗檔案
   hash；本次只驗 entry / analysis / bundle 三處紀錄互相一致。
3. **Focused test 補跑**：2026-12-11 重跑既有 showfloats sidebar
   測試（`test/ui.test.mjs` 的 money / people ledger 格式化與
   負值 money clamp），1 pass / 0 fail。此結果補充「當時紀錄」
   的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- 覆蓋範圍仍是單一存檔狀態、單一主畫面的一次唯讀觀察：無其他
  scene / 畫面轉換、無任何控制操作，modal 遮住中央場景且未
  觸碰；不建立 pixel-perfect parity、完整互動行為或 gameplay
  等價（U-0001 仍成立）。
- Money trend arrow caller 仍未解：截圖顯示 money 旁有箭頭，但
  ISIL 搜尋只找到 `moneyspeeds` 定義、無 caller；
  `MONEY_TREND_ARROW_CALLER_UNRESOLVED` 由驗證腳本鎖定，宣稱
  已解前須重新登記。status 維持 PARTIAL。
