# app / research 邊界（Phase 4，2026-12-10）

本 repo 同時包含可玩的本機原型（app）與逆向研究證據（research）。
本文件定義兩邊的邊界，避免研究結論被誤當成 app 已實作、或 app
變更未附證據。計數為 2026-12-10 `main` 的 tracked files 快照。

## 邊界表

| 區域 | 路徑 | 內容 | 變更要求 |
| --- | --- | --- | --- |
| app | `index.html`、`src/`（29 檔）、`favicon.*` | 本機原型入口與前端邏輯（`.mjs` + `styles.css`） | 行為變更需附 `test/*.test.mjs` 覆蓋；`npm test` 全綠 |
| app 測試 | `test/`（48 檔） | Node 內建 test runner 測試 | 缺私有 fixture 時明確 skip，不刪測試掩蓋 |
| research | `research/`（643 檔，含 `evidence/`） | 研究文件與證據 JSON/報告 | 新證據註明來源、日期與查核方式；不放 secrets/個人資料 |
| research 工具 | `scripts/`（184 檔）、`requirements-research.txt` | 分析/驗證腳本（Node、Python、shell 混雜） | 執行前讀腳本的輸入/輸出路徑；多數假設本機有原生 App/素材/`.venv`，不批次盲跑 |
| 證據彙整 | `replica-unknowns.md` | JSON 格式的證據/unknowns 彙整（見 `docs/replica-unknowns-index.md`） | 不搬移、不改名、不批次重寫；新項目依 template 登記 |
| 文件 | `README.md`、`docs/` | 入口說明、盤點與邊界文件 | 與實際結構不一致時以 repo 現況為準並修正文件 |

## 判定原則

1. **research 結論 ≠ app 已實作。** `replica-unknowns.md` 中
   `PASS` 表示該研究查核通過；app 是否已實作對應行為，要看
   `src/` 與 `test/`，不能由 research status 推論。
2. **app 行為變更要有測試證據。** 只改 `src/` 不附測試的變更，
   無法證明與原版行為一致；等價宣稱以
   `docs/replica-unknowns-index.md` 的 U-0001/U-0002 為準，
   目前完整等價未建立。
3. **跨邊界變更分開提交。** 同一個 PR 若同時改 app 與 research，
   內文需分別說明兩邊的證據，避免 review 時混淆。
4. **私有素材不進 repo。** `public/assets/`、`.research-cache/`、
   `research/private/` 已被 `.gitignore` 排除；clone 後缺素材時
   部分畫面/測試行為不同，屬預期限制，不是 bug。
5. **授權未定。** 本 repo 維持 Public（2026-12-10 已確認），
   但尚無 LICENSE，是否新增待 owner 決策；在決策前不要自行
   加入授權條款或宣稱可自由散布。

## 已知未定事項

- `c__DisplayClass80_0.cs`（0 byte）來源未明，待維護者查核，
  本文件不判定其歸屬（app 或 research）。
- `replica-unknowns.md` 的消費者尚未完全盤點，格式遷移
  （例如改副檔名或拆檔）需先列引用清單，見
  `docs/replica-unknowns-template.md`。
