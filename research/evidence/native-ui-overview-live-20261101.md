# 原作總覽畫面觀察（2026-11-01）

| 項目 | 觀測值 |
|---|---|
| 權威 | 已安裝原作畫面的唯讀觀察 |
| App | `/Applications/建立门派.app`，bundle id `com.hydrozoa.bac` |
| UnityFramework SHA-256 | `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a` |
| Window | `建立门派`，PID `89063`，window id `9075` |
| PNG 像素尺寸 | `2354 × 1776` |
| PNG SHA-256 | `eddfcf269c25c5a6043705d628b8fb951bf962fc39a144c7d6af4d5b054b5172` |
| 截圖 | [native-ui-overview-live-20261101.png](native-ui-overview-live-20261101.png) |

畫面是門派總覽：頂部有「行動、設施、門徒、道具、設置」分頁；左欄縱向顯示靈石、內外門弟子、閒置弟子、庇護民眾與人數上限、飛升人數、天梯修復進度等宗門摘要；中央顯示掌門資料、宗門大比、除魔衛道、編隊／自動編隊／治療全隊及出發入口；右欄是可捲動的事件記事。

這是單次靜態觀察，沒有操作原作。它證明該總覽畫面及區塊同時存在，不證明其他分頁、捲動內容、按鈕 callback、響應式尺寸、像素等價或本機原型行為相同。畫面中的人物詳情不在本次總覽抄錄範圍；與側欄速率直接相關的可見字串如下：

| 原作欄位 | 畫面字串 |
|---|---|
| 閒置弟子速率（`waimenspeed`） | `580+0/年` |
| 庇護民眾速率（`peoplespeed`） | `556.73萬+32.40/旬` |

畫面已觀測到非零庇護民眾速率；由於沒有以已知輸入控制原作存檔，這不能單獨驗證計算公式。

## REA 原生 UI 觀察補充

同日再以 REA `observe_native_ui` 對 PID `89063`、window `9075` 做唯讀擷取，沒有按鍵或點擊。REA 要求分析目標與被觀察程序的主 executable 相符：原分析 session 開在 `UnityFramework`，第一次擷取因目標不符被拒；切換到執行中 wrapper `ProductName` 後成功。執行中 wrapper 與安裝包內的 `ProductName` SHA-256 都是 `4b8d7973de58af1ac45519615d8318fa7407e50d439464b4de9967bf2cb992f7`。

REA 選取視窗截圖為 `1065 × 776`，SHA-256 `52be3f838f2aec9ed44c6b6811d6bf04788e3cdb8a964048fba07b7331b9963a`；完整 REA Evidence bundle 保存在 [native-ui-observation-20261101.rea.json](native-ui-observation-20261101.rea.json)，Evidence ID `ev_194a00b0e8b8faf20d4909591a5cd6ac86494156a8ee85491f7a629a54d32234`。Accessibility tree 只辨識到 Unity 畫布的通用節點，無法提取遊戲文字；本次 UI 結構以截圖為準。這是視窗範圍截圖，與上方 `2354 × 1776` 的畫面截圖範圍不同，不直接作像素差分。
