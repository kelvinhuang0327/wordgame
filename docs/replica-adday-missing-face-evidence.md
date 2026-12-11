# Adday missing-face genuine PARTIAL 證據登記（Phase 14，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）與
Phase 6–13 的逐項登記：24 個 `genuine_partial` 中，本次選 face
route / queue 類（8 項）的第一項
`native_person_adday_missing_face_route`。本文件只登記與驗證既有
證據，不更改任何 status、不宣稱缺口已關閉。
登記進度：10/24（尚餘 14）。

| Key | PARTIAL token |
| --- | --- |
| `native_person_adday_missing_face_route` | `PARTIAL_MODEL_ON_HASH_PINNED_PERSONSFACE_PARENT_GATES` |

## 可重跑查核

```sh
python3 scripts/verify_adday_missing_face_partial_evidence.py          # 人讀
python3 scripts/verify_adday_missing_face_partial_evidence.py --json   # 機器可讀
node --test test/replica-adday-missing-face-evidence.test.mjs
node --test --test-name-pattern="native adday (queues a missing|uses raw randomface)" test/game.test.mjs
```

## 登記結果（2026-12-11，基於 `main` f61b867）

1. **引用證據存在，現值登記為 pin**：`analysis_report`
   （`research/evidence/native-event81-113-prompt-analysis.json`，
   目前 SHA-256 `d9d592ae…f90`）與 analyzer
   （`scripts/analyze_native_event81_113_prompts.py`，目前
   SHA-256 `07701731…f97`）以測試鎖定現值為登記 pin：證據或
   analyzer 日後變動而未重新登記會失敗。
2. **歷史 pin drift 已登記**：entry 內的
   `analysis_report_sha256`（`feb563d9…696`）與報告目前 hash
   不一致，屬報告後續增補造成的歷史 pin drift。本次不改寫
   entry，只由驗證腳本回報 `pin_matches_current=false` 並由
   測試鎖定兩側值；任一側再變動都會失敗，提醒重新登記。
3. **Parent-gate 位址內部一致**：報告仍記錄九個 pinned 位址
   （current probe `0x00B0D07C`、父/母 probe `0x00B0D104` /
   `0x00B0D13C`、向量 retrieve `0x00B0D1CC` / `0x00B0D1F8`、
   beanface `0x00B0D214`、slot 0 寫入 `0x00B0D278`、raw
   randomface `0x00B0D2F0`、savenewface queue `0x00B0D350`）；
   entry 路由欄位仍明載 beanface 與「without root.beauty」的
   randomface 分支。驗證腳本把這些設為硬性檢查。
4. **邊界紀錄內部一致**：entry `limitations` 仍明載 malformed
   parent vector 只回報 unresolved、missing/null-vector 在
   `root.loadgame` 的 queue 行為未解、Unity RNG stream parity
   與 saveface flush/reload 接受度未驗證。驗證腳本把這些設為
   硬性檢查，避免未解邊界靜默消失。
5. **`source_hashes` 為 repo 外部來源，只登記不查核**：
   報告內的 UnityFramework / global-metadata / research-cache
   ISIL pin 指向已安裝原版 App 與本機研究快取，不在本 repo
   內；驗證腳本只回報 `external_not_in_repo`，不宣稱已驗證。
6. **Focused tests 補跑**：2026-12-11 重跑
   `test/game.test.mjs` 內兩個 adday face 測試（beanface
   雙親齊全、randomface 父親缺失），結果見 PR 說明。此結果
   補充「當時紀錄」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- Malformed parent vector 的 native exception boundary、
  missing/null-vector 在 `root.loadgame` 的 queue 行為仍未解。
- Unity RNG stream parity、dns.saveface flush/reload 與原版
  App 存檔接受度均維持原狀態（U-0001 仍成立）。
  status 維持 PARTIAL。
