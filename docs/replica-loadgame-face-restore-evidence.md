# Loadgame face-restore genuine PARTIAL 證據登記（Phase 15，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）與
Phase 6–14 的逐項登記：24 個 `genuine_partial` 中，本次選 face
route / queue 類（8 項）的第二項
`native_root_loadgame_face_restore_route`。本文件只登記與驗證既有
證據，不更改任何 status、不宣稱缺口已關閉。
登記進度：11/24（尚餘 13）。

| Key | PARTIAL token |
| --- | --- |
| `native_root_loadgame_face_restore_route` | `PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE` |

## 可重跑查核

```sh
python3 scripts/verify_loadgame_face_restore_partial_evidence.py          # 人讀
python3 scripts/verify_loadgame_face_restore_partial_evidence.py --json   # 機器可讀
node --test test/replica-loadgame-face-restore-evidence.test.mjs
node --test --test-name-pattern="converts native people|native person face import rejects" test/native-save-import.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 032e08a）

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
3. **Callsite 位址內部一致**：報告
   `loadgame_face_restore_route` 仍記錄六個 pinned 位址
   （key 讀取 `0x00C07618`、TryGetValue `0x00C0762C`、root0
   guard `0x00C07630`、out-vector 載入 `0x00C07634`、receiver
   還原 `0x00C07638`、savenewface callsite `0x00C07640`），
   且明載 TryGetValue bool 未被測試、root0 非 null 即呼叫
   savenewface（不論 lookup 結果）。entry 欄位仍明載
   `dns.personsface`（static +0x40）、key（person +0x28）、
   `dns.root0`（static +0x28）與 prototype 的
   `convertNativeSaveToGame` join / `nativeFaceSaveQueued`
   行為。驗證腳本把這些設為硬性檢查。
4. **邊界紀錄內部一致**：entry `limitations` 仍明載
   TryGetValue out-vector 無可見 success-result branch、
   null/missing-key serialization 未解、native queue
   flush/reload 與原版 App 接受度未驗證；報告 route 的
   `unresolved` 亦仍明載 malformed vectors 等未解。驗證腳本
   把這些設為硬性檢查，避免未解邊界靜默消失。注意：報告
   coverage 另有 missing-key 空字串序列化等較新證據，但
   entry limitations 未同步更新，本次只登記此不一致，
   不改寫 entry、不宣稱缺口關閉。
5. **`source_hashes` 為 repo 外部來源，只登記不查核**：
   報告內的 UnityFramework / global-metadata / research-cache
   ISIL pin 指向已安裝原版 App 與本機研究快取，不在本 repo
   內；驗證腳本只回報 `external_not_in_repo`，不宣稱已驗證。
6. **Focused tests 補跑**：2026-12-11 重跑
   `test/native-save-import.test.mjs` 內 face join/queue 與
   missing/null/empty vector 拒絕兩個測試，結果見 PR 說明。
   此結果補充「當時紀錄」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- Null/missing-key serialization（entry 紀錄）、malformed
  vectors、missing-field/malformed JSON deserialization 仍
  未解；entry 與報告 coverage 的紀錄不一致待後續同步。
- Native queue flush/reload 與原版 App 存檔接受度維持原
  狀態（U-0001 仍成立）。status 維持 PARTIAL。
