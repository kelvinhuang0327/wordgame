# 原生總覽順序比對（2026-11-01）

## 觀察

原作唯讀截圖 [native-ui-overview-live-20261101.png](native-ui-overview-live-20261101.png) 的中央欄先呈現掌門卡、大比入口、討伐隊伍；記事欄在右側。它是 2026-11-01 擷取的原作畫面，未操作控制項。

原型 [prototype-native-overview-gate-open-20261101.png](prototype-native-overview-gate-open-20261101.png) 由隔離的 headless Chrome 載入 `http://127.0.0.1:4174/`，CSS 視窗為 1177×888、DPR 2。截圖存檔尺寸為 2354×1776。為呈現大比入口，測試存檔由 `createGame('overview-order-gate')` 建立，僅設 `nativeSaveMaps.ints.waimen=3`、`championtime=1`；不是原作存檔，也不是同存檔比較。

原型中央欄 DOM 順序為掌門 → 大比入口 → 討伐隊伍 → 主峰 block0 摘要。一般新遊戲若大比條件未達成，入口會依原型的 gate 條件隱藏；無入口狀態另見 [prototype-native-overview-order-20261101.png](prototype-native-overview-order-20261101.png)。原型排序由 [src/main.mjs](../../src/main.mjs) 的 `overviewPage()` 控制（第 1484 行）。

## 驗證與界線

既有 `test/ui.test.mjs` 的兩項聚焦測試通過：`overview reproduces the native leader and hunt actions, including direct roster entry`、`overview reproduces the observed block0 main-peak values and native controls`（2 passed；105 個不符合名稱篩選的測試略過）。

此項確認首屏區塊排序比原生截圖更接近；不代表像素、按鈕 callback、同存檔內容或整體行為等價。原生主峰 block0 的精確位置仍未知，故總覽路由維持部分完成。
