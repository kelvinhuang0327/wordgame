# Disstartgame founder-face genuine PARTIAL 證據登記（Phase 16，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）與
Phase 6–15 的逐項登記：24 個 `genuine_partial` 中，本次選 face
route / queue 類（8 項）的第三項
`native_disstartgame_founder_face_route`。本文件只登記與驗證既有
證據，不更改任何 status、不宣稱缺口已關閉。
登記進度：12/24（尚餘 12）。

| Key | PARTIAL token |
| --- | --- |
| `native_disstartgame_founder_face_route` | `PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE` |

## 可重跑查核

```sh
python3 scripts/verify_disstartgame_founder_face_partial_evidence.py          # 人讀
python3 scripts/verify_disstartgame_founder_face_partial_evidence.py --json   # 機器可讀
node --test test/replica-disstartgame-founder-face-evidence.test.mjs
node --test --test-name-pattern="fresh startup queues the supplied founder face" test/game.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 9723203）

1. **引用證據存在，現值登記為 pin**：`analysis_report`
   （`research/evidence/native-event81-113-prompt-analysis.json`，
   目前 SHA-256 `d9d592ae…f90`）與 analyzer
   （`scripts/analyze_native_event81_113_prompts.py`，目前
   SHA-256 `07701731…f97`）以測試鎖定現值為登記 pin：證據或
   analyzer 日後變動而未重新登記會失敗。
2. **歷史 pin drift 已登記**：entry 內的
   `analysis_report_sha256`（`feb563d9…696`）與報告目前 hash
   不一致，屬報告後續增補造成的歷史 pin drift（與 Phase 14/15
   同一報告、同一 drift）。本次不改寫 entry，只由驗證腳本回報
   `pin_matches_current=false` 並由測試鎖定兩側值；任一側再變動
   都會失敗，提醒重新登記。
3. **Callsite 位址內部一致**：報告
   `disstartgame_founder_face_route` 仍記錄兩個 pinned 位址
   （personsface lookup `0x00B610DC`、savenewface callsite
   `0x00B610E4`），且明載 `root.disstartgame()`、
   `dns.personsface`（static +0x40）與 prototype 保留 validated
   supplied founder vector 並標記 `nativeFaceSaveQueued`。
   entry 欄位仍明載 callsite `0x00B610E4` 與
   `founderAppearance` / `createGame` 行為。驗證腳本把這些設為
   硬性檢查。
4. **邊界紀錄內部一致**：entry `limitations` 仍明載 native
   initial founder vector sourcing 未建立、missing/null lookup
   queue 行為與 native queue flush/reload 接受度未驗證；報告
   route 的 `unresolved` 亦仍明載 founder vector 確切來源與
   missing lookup 行為仍 partial。驗證腳本把這些設為硬性檢查，
   避免未解邊界靜默消失。
5. **`source_hashes` 為 repo 外部來源，只登記不查核**：
   報告內的 UnityFramework / global-metadata / research-cache
   ISIL pin 指向已安裝原版 App 與本機研究快取，不在本 repo
   內；驗證腳本只回報 `external_not_in_repo`，不宣稱已驗證。
6. **Focused test 補跑**：2026-12-11 重跑 `test/game.test.mjs`
   內 fresh startup founder face queue 測試，結果見 PR 說明。
   此結果補充「當時紀錄」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- Native initial founder vector 的確切來源、missing/null lookup
  queue 行為仍未解。
- Native queue flush/reload 與原版 App 存檔接受度維持原
  狀態（U-0001 仍成立）。status 維持 PARTIAL。
