# Overview order genuine PARTIAL 證據登記（Phase 11，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）、
Phase 6 的 event-148、Phase 7 的 main-peak、Phase 8 的
ui-observation、Phase 9 的 equipment soul-face 與 Phase 10 的
overview visual-revision 登記：24 個 `genuine_partial` 中，本次
選 UI / visual / 原版 runtime 類（7 項）裡三組截圖 pin 目前
全數吻合的最小可驗證切口——prototype overview order 一項。
本文件只登記與驗證既有證據，不更改任何 status、不宣稱缺口
已關閉。登記進度：7/24（尚餘 17）。

| Key | PARTIAL token |
| --- | --- |
| `prototype_native_overview_order_20261101` | `PARTIAL_SAME_SAVE_AND_BLOCK0_POSITION_UNVERIFIED` |

## 可重跑查核

```sh
python3 scripts/verify_overview_order_partial_evidence.py          # 人讀
python3 scripts/verify_overview_order_partial_evidence.py --json   # 機器可讀
node --test test/replica-overview-order-evidence.test.mjs
node --test --test-name-pattern='overview reproduces' test/ui.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 650c3c2）

1. **三組截圖 pin 全數吻合（Phase 5 只驗報告存在，本次驗
   hash）**：native overview（`eddfcf26…172`）、prototype
   overview（`f9f62792…6a6`）與 prototype gate-open
   （`ddea0bae…79c`），目前檔案 SHA-256 與 entry 登記 pin
   逐一完全吻合。驗證腳本把三組 pin 設為硬性檢查：證據
   截圖日後變動而未重新登記會失敗。
2. **報告存在，現值登記為 pin**：`report`
   （`research/evidence/prototype-native-overview-order-20261101.md`，
   目前 SHA-256 `8b4f48df…ba2`）在 entry 內原無 pin，本次以
   測試鎖定現值為登記 pin。
3. **歷史 source pin 已登記 drift，不宣稱吻合**：entry
   `source`（`src/main.mjs`）的 pin 已 drift——該檔案在
   2026-11-01 擷取後合法演進。驗證腳本只回報其狀態、不作
   硬性檢查；引用擷取結論時應注意它描述的是當時快照。
4. **邊界紀錄內部一致**：`overview_dom_order` 四個區塊、
   `synthetic_gate_state`（`waimen=3`、`championtime=1`）與
   登記一致；`scope_note` 仍明載原型用隔離合成存檔、不是
   原版存檔，且 block0 精確位置仍未知；`interaction` 仍為
   `none in native app; prototype screenshot only`。驗證腳本
   把這些設為硬性檢查，避免未解邊界靜默消失。
5. **Focused tests 補跑**：2026-12-11 重跑報告登記的兩項
   overview 測試（native leader/hunt actions、block0
   main-peak values），結果見 PR 說明。此結果補充「當時
   紀錄」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- Same-save 對照仍未建立：原型截圖用隔離合成存檔
  （`waimen=3`、`championtime=1`），不是原版同存檔對照
  （U-0001 仍成立）。
- 原版 block0 精確位置、pixel parity、按鈕 callback、
  whole-app / gameplay 等價與原版 App 受控互動均維持
  原狀態。status 維持 PARTIAL。
