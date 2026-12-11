# Overview visual-revision genuine PARTIAL 證據登記（Phase 10，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）、
Phase 6 的 event-148、Phase 7 的 main-peak、Phase 8 的
ui-observation 與 Phase 9 的 equipment soul-face 登記：24 個
`genuine_partial` 中，本次選 UI / visual / 原版 runtime 類
（7 項）裡五組截圖 pin 目前全數吻合的最小可驗證切口——
prototype overview visual revision 一項。本文件只登記與驗證
既有證據，不更改任何 status、不宣稱缺口已關閉。

| Key | PARTIAL token |
| --- | --- |
| `prototype_native_overview_visual_revision_20261101` | `PARTIAL_FULL_GAMEPLAY_AND_PIXEL_PARITY` |

## 可重跑查核

```sh
python3 scripts/verify_overview_visual_revision_partial_evidence.py          # 人讀
python3 scripts/verify_overview_visual_revision_partial_evidence.py --json   # 機器可讀
node --test test/replica-overview-visual-revision-evidence.test.mjs
node --test --test-name-pattern='overview reproduces' test/ui.test.mjs
node --test --test-name-pattern='event34 renders a resumable' test/ui.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 4309633）

1. **五組截圖 pin 全數吻合（Phase 5 只驗報告存在，本次驗
   hash）**：native window overview（`52be3f83…63a`）、
   prototype overview final（`68498a5b…724`），以及 event-34
   確認框三張（native observation `fc159a8a…0e`、prototype
   prompt `b4d576e4…55`、punctuation wrap `19ec25b2…55`），
   目前檔案 SHA-256 與 entry 登記 pin 逐一完全吻合。驗證
   腳本把五組 pin 設為硬性檢查：證據截圖日後變動而未重新
   登記會失敗。
2. **報告與證據包存在，現值登記為 pin**：`report`
   （`research/evidence/prototype-native-overview-visual-revision-20261101.md`，
   目前 SHA-256 `ca32f969…742`）與 `native_evidence_bundle`
   （`research/evidence/native-ui-observation-20261101.rea.json`，
   目前 SHA-256 `3098c727…11b`）在 entry 內原無 pin，本次以
   測試鎖定現值為登記 pin。
3. **歷史 source pin 已登記 drift，不宣稱吻合**：entry
   `source_files` 中 3 個檔案（`src/main.mjs`、`src/styles.css`、
   `test/ui.test.mjs`）的 pin 皆已 drift——這些檔案在
   2026-11-01 擷取後合法演進。驗證腳本只回報其狀態、不作
   硬性檢查；引用擷取結論時應注意它描述的是當時快照。
4. **邊界紀錄內部一致**：`scope_note` 仍明載 font
   rasterization、countdown progression、other-screen parity
   與 full gameplay equivalence 未驗證；`native_interaction`
   仍為 `none`；九路由 responsive smoke 紀錄（routes 9 條、
   overflow 與 page errors 皆空）一致。驗證腳本把這些設為
   硬性檢查，避免未解邊界靜默消失。
5. **Focused tests 補跑**：2026-12-11 重跑報告登記的兩項
   overview 測試（native leader/hunt actions、block0
   main-peak values）與 event-34 relationship decision 測試，
   3 pass / 0 fail。此結果補充「當時紀錄」的時效，不關閉
   下列缺口。

## 仍未驗證（不因本次登記而改變）

- Full gameplay 與 pixel parity 仍未建立：原型截圖用隔離
  合成存檔（`waimen=3`、`championtime=1`），不是原版同存檔
  對照；兩張圖尺寸相同（1065×776）但未做 pixel-diff
  （U-0001 仍成立）。
- Font rasterization、countdown progression（合成 60s vs
  原版 34s）、其他畫面 parity、按鈕 callback 與原版 App
  受控互動均維持原狀態。status 維持 PARTIAL。
