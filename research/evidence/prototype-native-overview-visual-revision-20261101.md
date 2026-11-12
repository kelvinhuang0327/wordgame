# 原生總覽視覺修訂（2026-11-01）

## 比對依據

原生視窗圖 [native-ui-window-overview-20261101.png](native-ui-window-overview-20261101.png) 是從唯讀 REA 證據包 [native-ui-observation-20261101.rea.json](native-ui-observation-20261101.rea.json) 內的 selected-window PNG 還原，尺寸 1065×776；其 SHA-256 與證據包記錄相同。原生控制項未操作。

原型 [prototype-native-overview-final-20261101.png](prototype-native-overview-final-20261101.png) 由隔離 headless Chrome 開啟 `http://127.0.0.1:4174/` 擷取，CSS viewport 1065×776、DPR 1，輸出尺寸同為 1065×776。兩張圖的像素尺寸相同，但遊戲進度與渲染器不同，沒有做 pixel-diff 或同存檔比對。

## 修訂內容

[overviewPage()](../../src/main.mjs) 現在把總覽排成掌門、大比入口、討伐、主峰 block0；大比仍遵循原型已映射的入口 gate。掌門與大比區塊改為原生截圖中的中央標題線與無卡片背景，大比獎品按鈕填滿內容寬度。討伐列改為「前往 → 地點 → 預期勝率」，使用單一地點箭頭，隊伍按鈕與出發按鈕也按原生截圖調整。1065×776 下原型視窗填滿畫面，頂欄、側欄、中央內容起點分別量得：頂欄 1065×32；總覽主區從 x=307 起，寬 450；掌門 y=154、高 180；大比 y=356、高 102；討伐出發鈕 y=751、高 48；block0 摘要從 y=799 開始，不擠入這張首屏。

左資源列高度與欄位起點也按同一張原生截圖調整。右側記事內容使用新遊戲樣本，記事數量及內容自然不同，故只比對容器和文字尺度，不主張記事內容相同。

後續在同尺寸的九條原型路由巡看中，弟子頁中央名冊曾因雙欄最小寬度而產生 52px 內部橫向溢出。已只在 851–1120px 桌面視窗範圍收窄弟子雙欄配置；目前 overview、production、disciples、library、settings、exploration、market、battle、chronicle 九條路由的主內容寬度均為 572/572，文件寬度 1065，沒有頁面錯誤。這是原型可用性修正，沒有改動總覽截圖。

## 事件確認框比對

唯讀原生圖 [native-ui-observation-20261029.png](native-ui-observation-20261029.png) 顯示「望虹在遊歷時和星機閣的孟玉互通心意，意欲結為道侶，是否同意」及剩餘 34 秒。隔離原型以事件 34 合成相同名字與家族，初始截圖為 [prototype-native-event34-prompt-20261101.png](prototype-native-event34-prompt-20261101.png)，顯示同一句文案與 60 秒初始倒數。

依原生圖，確認框以 32px 標題列下方的遊戲區置中，且「是／否」按鈕列置中時不把倒數計入按鈕群組寬度。已在 851–1120px 桌面尺寸套用此佈局。DOM 量得面板 `[323,299,414,206]`、文字 `[340,316,381,62]`、按鈕 `[399,455,95,43]` 與 `[566,455,95,43]`、倒數 `[664,466,35,21]`；原生畫面目視約落在 x=323、y=298，按鈕與倒數相對位置已校準。Chromium 原先把第一個中文逗號留在第一行末端；現在 event 34 將第一個逗號與後一字包成不可拆分的 inline block，使逗號在可用空間不足時與後字一起移至第二行，保留「互通心意」完整留在第一行。新截圖 [prototype-native-event34-punctuation-wrap-20261101.png](prototype-native-event34-punctuation-wrap-20261101.png) 是載入本機正式 CSS 後注入精確提示 DOM 的隔離版面檢查，不是遊戲 callback 實測；量得逗號 y=352、首行 y=320。倒數仍為合成的 60s，原生截圖為 34s；字型光柵和倒數變化未逐幀比較。未操作原生或原型選項。

## 驗證與界線

`node --check src/main.mjs` 通過。既有 `test/ui.test.mjs` 兩項總覽測試通過（2 passed、0 failed；105 項因名稱篩選略過）：`overview reproduces the native leader and hunt actions, including direct roster entry`、`overview reproduces the observed block0 main-peak values and native controls`。本次 event 34 UI 測試亦通過（1 passed、106 項因名稱篩選略過），production CSS DOM 檢查確認逗號與後字在 850、851、900、1060、1120、1121px 下均不拆行，六種寬度均無水平溢位或頁面錯誤。完整專案測試 `node --test test/*.test.mjs` 通過 737/737，無失敗、略過或取消。

原型總覽畫面以 `createGame('凌霄宗')` 建立隔離新存檔，僅設 `nativeSaveMaps.ints.waimen=3`、`championtime=1` 以顯示大比入口；它不是原作存檔。事件確認框也使用隔離合成狀態，倒數值與人物進度不同。九路由檢查只確認載入、主內容寬度和頁面錯誤，不代表各頁視覺或功能都與原生相同。原生 block0 的精確捲動位置、其他頁面細節、按鈕 callback、全程玩法和整體像素等價仍未完成；總覽路由維持部分完成。
