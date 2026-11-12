# 2026-10-30 道侶提議倒數位置修正

## 證據與差距

原版事件 78 截圖顯示「否」按鈕右側另有倒數文字 `(9s)`；原型同事件截圖則把 `(60s)` 放在按鈕內。原版截圖為 2212×1638，原型截圖為 2232×1402，故本次只比較倒數相對按鈕的位置，不以不同視窗尺寸宣稱像素等價。

- 原版：[`native-event78-prompt-20261029.png`](../../private/runtime/native-event78-prompt-20261029.png)
- 修正前原型：[`prototype-event78-prompt-20261029.png`](../../private/runtime/prototype-event78-prompt-20261029.png)
- 原版唯讀觀察與 callback 限制：[event 78／79 分析](20261023-relationship-event-78-79-analysis.md)

## 修正

共用 `nativeRelationshipChoiceModal` 現在將倒數文字放在「否」按鈕外側、緊鄰按鈕右方；按鈕文案回到單獨的「否」。倒數模式、60 秒預設值、每秒更新及逾時 callback 均未改動。事件 34、51、71、78、164 共用此 renderer，因此它們也採用相同 DOM 排列；目前只有事件 78 有原版截圖直接支持這項視覺比對。

## 驗證

- `node --check src/main.mjs`：通過。
- `node --test --test-reporter=spec test/ui.test.mjs`：94/94 通過。
- `node --test --test-reporter=spec test/*.test.mjs`：647/647 通過。
- `http://localhost:4174/`：HTTP 200。

原版未點選選項；尚未驗證原生倒數 cadence、timeout outcome、共用 helper 的逐事件視覺一致性、文字換行或像素布局。修正前截圖不代表修正後的實際畫面截圖。

## 2026-10-30 原版當前存檔觀察補充

- 原版視窗以只讀截圖擷取，視窗 PID 13503、window ID 2438；UnityFramework SHA-256 為 `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`。
- 截圖：[`native-event78-prompt-current-20261030.png`](../../private/runtime/native-event78-prompt-current-20261030.png)，1403×1096，SHA-256 `fff1a47f7f83cb836b638f78cbdc5125261dd377c8462a0ad51934c94410f653`。
- 畫面顯示道侶提議確認框；「(7s)」在「否」按鈕外側緊鄰右方，與原型修正後的 DOM 排列一致。這是一次畫面快照，沒有點選選項。
- 本次只觀察到剩餘值 7 秒。未觀測倒數起始值、逐秒節奏、逾時後的 callback 或遊戲存檔重載結果；不據此宣稱完整事件等價。

## 2026-10-30 修正後原型畫面補充

- 將修正後的本機原型畫面保存為 [`prototype-event78-prompt-current-20261030.png`](../../private/runtime/prototype-event78-prompt-current-20261030.png)，畫面尺寸 1357×1017，SHA-256：`b974e36ff60a35111998ba8d7cc9505a2fa715a47c3962e02ba0f20015d592ac`。
- 並排目視可確認原版與修正後原型都把倒數放在「否」按鈕外側、緊鄰右方。原版截圖 1403×1096；原型截圖 1357×1017，人物文字、背景存檔與倒數值也不同，因此只記錄相對位置一致，不宣稱像素等價。
- 這張原型截圖顯示 60 秒初始文案；原版唯讀截圖只捕捉到 7 秒剩餘值。倒數週期、逾時 callback、字型光柵與原生其他提示框仍未驗證。
