# wordgame

`package.json` 將本專案描述為「REA research and a local playable recreation
prototype for 建立门派」（套件名稱 `sect-recreation-research`，`private: true`）。
根目錄 `index.html` 是本機原型入口，載入 `src/main.mjs` 與 `src/styles.css`。

> **公開 repo：** 維護者已於 2026-12-10 確認本 repo 維持 Public。請勿將
> secrets、個人資料或未確認授權的素材提交進來。

## 目錄結構（依目前 repo 內容）

| 路徑 | 說明 |
| --- | --- |
| `index.html` | 本機原型頁面入口 |
| `src/` | 原型前端邏輯（`.mjs`）與 `styles.css` |
| `test/` | Node 內建 test runner 測試（`*.test.mjs`，另有 `test/helpers/`） |
| `scripts/` | 本機伺服器、研究/分析與驗證腳本（Node `.mjs`、Python、shell 混雜） |
| `research/` | 研究文件與證據資料 |
| `replica-unknowns.md` | 大型（約 2.4 MB）待確認事項/證據彙整檔（內容實為 JSON）；索引與拆解見 `docs/replica-unknowns-index.md`，勿直接手改或搬移 |
| `docs/app-research-boundary.md` | app（`index.html`/`src/`）與 research 的邊界與判定原則 |
| `requirements-research.txt` / `.lock` | Python 研究環境依賴（目前直接依賴為 UnityPy） |
| `c__DisplayClass80_0.cs` | 根目錄的 0-byte 檔案，來源未明、待維護者查核；本文件不判定其用途，也未刪除它 |

## 本機執行原型（Node）

需求：Node.js（repo 未宣告 `engines`；CI（`.github/workflows/ci.yml`）與本機驗證
都使用 Node 24）。原型與測試只用 Node 內建模組，執行前不一定要安裝依賴；
`devDependencies` 中的 `rea-agents` 是研究工具鏈，僅在需要時安裝：

```sh
npm ci            # 僅在需要研究工具鏈時
npm start         # node scripts/serve_game.mjs
```

伺服器預設綁定 `http://127.0.0.1:4174`，可用環境變數 `PORT` 覆寫。
注意 `public/assets/` 已被 `.gitignore` 排除，clone 後可能缺少本機素材，
部分畫面/測試在素材缺失時行為會不同。

## 測試

```sh
npm test              # node --test test/*.test.mjs
npm run test:browser  # 用系統已裝的 Chrome 開遊戲玩一小段
```

每個 PR 與 main 的推送都會由 GitHub Actions 跑這兩項和
`python3 scripts/scan_secrets.py`。

測試狀態（2026-12-10，Phase 2 修復後）：1151 個測試中 1144 通過、
0 失敗、7 skipped（缺私有 fixture 時明確 skip，不以刪除測試掩蓋）。

## Python 研究腳本

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-research.txt
```

`package.json` 內有大量 `analyze:*` / `inspect:*` / `verify:*` scripts，
多數假設本機已有原生 App、素材、`.venv` 或研究快取（`.research-cache/`、
`research/private/` 均被 `.gitignore` 排除）。這些前置條件未在 repo 內
完整文件化，執行前請先讀對應腳本，不要在不了解輸入/輸出路徑時批次執行。

## 已知限制與待確認

- 無 `engines` 宣告、無 build/lint script；CI 只跑既有 `npm test`。
- `replica-unknowns.md` 體積大且副檔名與內容格式待確認，整理方式見
  `docs/replica-unknowns-template.md`，未確認消費者前不要搬移或改名。
- `c__DisplayClass80_0.cs`（0 byte）來源待查核。
