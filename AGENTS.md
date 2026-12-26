# AGENTS.md

給 Codex／Claude Code 等 coding agent 的規則。提示詞寫「須使用 /fable-method」時，指的就是下面這一節。

## /fable-method

1. 一個 PR 修掉整類問題，不只修單一案例。
2. 用表格驅動測試涵蓋整類案例。
3. CI 綠燈是唯一的驗收標準。
4. 不開只有文件、只有釘選雜湊或只有逐項 verifier 的 PR。

最小文件治理、最大實作，不新增沒有意義的檢核。

## 指令（與 `.github/workflows/ci.yml` 相同；Node 24）

- 測試：`npm test`（`node --test test/*.test.mjs`；只用 Node 內建模組，不需 `npm ci`）
- Secret scan：`python3 -B scripts/scan_secrets.py`（掃所有追蹤檔，有發現即失敗）
- 瀏覽器流程：`npm run test:browser`（用系統已裝的 Chrome 開遊戲玩一小段；沒有 Chrome 會失敗，CI 以外可設 `WORDGAME_BROWSER_TEST=skip`，會印出 NOT RUN）
- 沒有 build、lint、typecheck 或測試資料庫。`npm ci` 只在需要研究工具鏈時才用。

## 必知事項

- CI 在測試後檢查 `git status --porcelain` 必須為空：測試不可修改或新增任何追蹤中的檔案。
- 這是公開 repo：不可 commit 任何秘密；scan 只輸出 `path:line: type`。
- `public/assets/`、`research/private/`、`.research-cache/` 不進版控；缺私有 fixture 的測試要明確 skip，不可刪測試。
- `*.log` 刻意不忽略：追蹤中的研究證據包含 `.log` 檔。
- `analyze:*`／`inspect:*` scripts 多半需要本機原生 App 或素材，CI 不跑。
