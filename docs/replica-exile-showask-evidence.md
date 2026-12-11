# Exile shared-showask genuine PARTIAL 證據登記（Phase 12，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）、
Phase 6 的 event-148、Phase 7 的 main-peak、Phase 8 的
ui-observation、Phase 9 的 equipment soul-face、Phase 10 的
overview visual-revision 與 Phase 11 的 overview order 登記：
24 個 `genuine_partial` 中，本次選 UI / visual / 原版 runtime
類（7 項）裡截圖 pin 目前吻合的最小可驗證切口——exile shared
showask observation 一項。本文件只登記與驗證既有證據，不更改
任何 status、不宣稱缺口已關閉。登記進度：8/24（尚餘 16）。

| Key | PARTIAL token |
| --- | --- |
| `native_exile_shared_showask_ui_observation_20261029` | `PARTIAL_EXILE_SPECIFIC_LIVE_BEHAVIOR` |

## 可重跑查核

```sh
python3 scripts/verify_exile_showask_partial_evidence.py          # 人讀
python3 scripts/verify_exile_showask_partial_evidence.py --json   # 機器可讀
node --test test/replica-exile-showask-evidence.test.mjs
node --test --test-name-pattern='expulsion applies|expulsion preserves|native expulsion applies' test/game.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 9bf4653）

1. **截圖 pin 吻合（Phase 5 只驗報告存在，本次驗 hash）**：
   shared showask 截圖
   （`research/evidence/native-ui-observation-20261029.png`，
   `fc159a8a…90e`）目前檔案 SHA-256 與 entry 登記 pin 完全
   吻合。驗證腳本把此 pin 設為硬性檢查：證據截圖日後變動
   而未重新登記會失敗。
2. **引用報告存在，現值登記為 pin**：`source_report`
   （`research/evidence/native-ui-observation-20261029.json`，
   目前 SHA-256 `efd60e8b…790`）與 exile linkage evidence
   （`research/evidence/native-exile-button-binding-analysis.json`，
   目前 SHA-256 `dc6a793f…66f`）在 entry 內原無 pin，本次以
   測試鎖定現值為登記 pin。
3. **UnityFramework pin 為 repo 外部二進位，只登記不查核**：
   entry `target.unityframework_sha256` 指向已安裝原版 App
   的二進位，不在本 repo 內；驗證腳本只回報
   `external_not_in_repo`，不宣稱已驗證。
4. **邊界紀錄內部一致**：`visible_controls`（是／否）、
   countdown 樣本（34 秒）、localized prompt
   （「確定要將此人逐出師門嗎？」）與登記一致；`scope` 仍
   明載擷取的 prompt 不是 exile prompt、未按任何原版對話框
   控制；`limitations` 仍明載 live exile button 未啟動、
   pixel-level matching 未量測、callback 執行仍未驗證；
   `visual_review` 仍明載不是 pixel-diff 量測。驗證腳本把
   這些設為硬性檢查，避免未解邊界靜默消失。
5. **Focused tests 補跑**：2026-12-11 重跑 entry 登記的
   expulsion focused tests（applies / preserves / native
   expulsion applies），結果見 PR 說明。此結果補充「當時
   紀錄」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- Exile-specific live behavior 仍未觸發：原版 App 未實際
  呈現 askexile prompt，live exile button 未啟動（U-0001
  仍成立）。
- Exile-specific countdown、pixel parity、callback 執行、
  Unity RNG parity 與 year-boundary history timing 均維持
  原狀態。status 維持 PARTIAL。
