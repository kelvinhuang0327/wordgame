# Adday existing-face requeue genuine PARTIAL 證據登記（Phase 17，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）與
Phase 6–16 的逐項登記：24 個 `genuine_partial` 中，本次選 face
route / queue 類（8 項）的第四項
`native_person_adday_existing_face_requeue`。本文件只登記與驗證
既有證據，不更改任何 status、不宣稱缺口已關閉。
登記進度：13/24（尚餘 11）。

| Key | PARTIAL token |
| --- | --- |
| `native_person_adday_existing_face_requeue` | `PARTIAL_ARCHIVE_EQUIVALENT_MODEL` |

## 可重跑查核

```sh
python3 scripts/verify_adday_existing_face_requeue_partial_evidence.py          # 人讀
python3 scripts/verify_adday_existing_face_requeue_partial_evidence.py --json   # 機器可讀
node --test test/replica-adday-existing-face-requeue-evidence.test.mjs
node --test --test-name-pattern="queued generated-person faces|queued JsonUtility null|explicit queue order" test/native-archive-view.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 72144d1）

1. **引用證據存在，現值登記為 pin**：`analysis_report`
   （`research/evidence/native-event81-113-prompt-analysis.json`，
   目前 SHA-256 `d9d592ae…f90`）與 analyzer
   （`scripts/analyze_native_event81_113_prompts.py`，目前
   SHA-256 `07701731…f97`）以測試鎖定現值為登記 pin：證據或
   analyzer 日後變動而未重新登記會失敗。
2. **歷史 pin drift 已登記**：entry 內的
   `analysis_report_sha256`（`feb563d9…696`）與報告目前 hash
   不一致，屬報告後續增補造成的歷史 pin drift（與 Phase 14–16
   同一報告、同一 drift）。本次不改寫 entry，只由驗證腳本回報
   `pin_matches_current=false` 並由測試鎖定兩側值；任一側再變動
   都會失敗，提醒重新登記。
3. **四條 requeue route 位址內部一致**：報告
   `existing_adday_face_requeue_routes` 仍記錄四條 route，每條
   含 face lookup / person-id load / TryGetValue / saveface
   四個 pinned 位址（saveface 分別為 `0x00B14C9C`、
   `0x00B15A38`、`0x00B16120`、`0x00B17D6C`，與 entry
   `call_sites` 逐一相符），且明載 valid `dns.personsface`
   vector 保留並排隊、lookup miss 時 `savenewface` 收到 null
   （JsonUtility 結果為空字串）、malformed vector 仍未解。
   entry 欄位仍明載 `dns.personsface`（static +0x40）、key 為
   existing person ID（person +0x28）與 prototype 保留 valid
   vector 並標記 `nativeFaceSaveQueued`、archive projection
   去重。驗證腳本把這些設為硬性檢查。
4. **方法名拼寫差異如實登記**：entry 記錄 native method 為
   `person.adday()`，報告四條 route 記錄為 `person.addday()`。
   本次不改寫任一側，驗證腳本分別鎖定兩種拼寫；日後若要
   統一，需刻意重新登記。
5. **邊界紀錄內部一致**：entry `limitations` 仍明載四個
   callsite 在 key 缺席時可 enqueue null/missing TryGetValue
   out-vector 且該 queue payload 未建模、queue order/
   multiplicity 與 flush/reload 行為未建模。驗證腳本把這些
   設為硬性檢查，避免未解邊界靜默消失。
6. **`source_hashes` 為 repo 外部來源，只登記不查核**：
   報告內的 UnityFramework / global-metadata / research-cache
   ISIL pin 指向已安裝原版 App 與本機研究快取，不在本 repo
   內；驗證腳本只回報 `external_not_in_repo`，不宣稱已驗證。
7. **Focused tests 補跑**：2026-12-11 重跑
   `test/native-archive-view.test.mjs` 內 queued face
   projection、queued null 空字串與 queue order 三個測試，
   結果見 PR 說明。此結果補充「當時紀錄」的時效，不關閉
   下列缺口。

## 仍未驗證（不因本次登記而改變）

- Key 缺席時 null/missing TryGetValue out-vector 的 queue
  payload、queue order/multiplicity 仍未建模；malformed
  vector 仍未解。
- Native queue flush/reload 與原版 App 存檔接受度維持原
  狀態（U-0001 仍成立）。status 維持 PARTIAL。
