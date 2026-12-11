# Equipment soul-face genuine PARTIAL 證據登記（Phase 9，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）、
Phase 6 的 event-148、Phase 7 的 main-peak 與 Phase 8 的
ui-observation 登記：24 個 `genuine_partial` 中，本次選 UI /
visual / 原版 runtime 類（7 項）裡分析報告 pin 目前吻合的最小
可驗證切口——equipment soul-face display 一項。本文件只登記與
驗證既有證據，不更改任何 status、不宣稱缺口已關閉。

| Key | PARTIAL token |
| --- | --- |
| `native_equipment_soul_face_display` | `PARTIAL_VISUAL_PARITY` |

## 可重跑查核

```sh
python3 scripts/verify_equipment_soul_face_partial_evidence.py          # 人讀
python3 scripts/verify_equipment_soul_face_partial_evidence.py --json   # 機器可讀
node --test test/replica-equipment-soul-face-evidence.test.mjs
node --test --test-name-pattern='dns.randomsoulface maps its selector' test/game.test.mjs
node --test --test-name-pattern='equipment library previews only a mapped native soul face' test/ui.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 9cff902）

1. **報告 pin 吻合（Phase 5 只驗存在，本次驗 hash）**：
   `report`（`research/evidence/native-equipment-soul-face-analysis.json`）
   的 `report_sha256` 與目前檔案 SHA-256 **完全吻合**
   （`bf11361a…564`），即目前報告正是登記所 pin 的版本。驗證
   腳本把此 pin 設為硬性檢查：報告日後再變動而未重新登記會
   失敗。
2. **報告內部一致**：報告 status 仍為
   `PASS_HASH_PINNED_SOUL_FACE_GENERATION_AND_QUEUE`、prototype
   仍為 `PARTIALLY_MODELED`、`known_limits` 4 項仍在；7 組
   raw slice（randomsoulface、person.addday soul-face branch、
   savenewequipface、Dictionary set_Item、slot-9 cloth guard、
   base cloth assignment、slot-9 sprite guard）的長度與位址
   區間一致，且巢狀副本與 `raw_slices` 彙總互相吻合。這些
   slice pin 指向原版 binary 區段，binary 不在本 repo，無法
   在此驗檔案 hash；本次只驗紀錄內部一致。
3. **歷史 source pin 已登記 drift，不宣稱吻合**：報告
   `sources` 中 4 個 repo 內檔案（face rendering / generation
   分析、`src/native-person-appearance.mjs`、`src/game.mjs`）
   的 pin 皆已 drift——這些檔案在 2026-10-29 分析後合法演進。
   驗證腳本只回報其狀態、不作硬性檢查；引用報告結論時應注意
   它描述的是當時快照。
4. **Current installed save 摘要與證據檔一致**：entry 的
   `current_installed_save` 摘要（people / equipment / face
   rows / vectors / duplicates / conflicts / orphans / invalid /
   archive records、http status、checked_at）與
   `research/evidence/native-save-equipment-faces-current-import-20261029.json`
   逐欄吻合，該檔目前 SHA-256 為 `df6d7852…fc9`（原登記無
   pin，本次以測試鎖定為登記 pin），且其 `limitations` 仍在。
5. **Focused tests 補跑**：2026-12-11 重跑 entry 登記的兩個
   focused tests（`test/game.test.mjs` 的 randomsoulface
   selector / save queue、`test/ui.test.mjs` 的 equipment
   soul-face preview dialog），2 pass / 0 fail。此結果補充
   「當時紀錄」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- Visual / pixel parity 仍未建立：slot 9 = -1 時本機預覽用
  prefab default `c4_cloth8` 與中性 RGBMA，但 runtime instance
  狀態、受控原版 App 視覺對照與最終像素仍未驗證（U-0001 仍
  成立）。
- 既有原版存檔 face-vector 匯入、save queue 後續 transport /
  backend persistence、Unity RNG parity 均維持原狀態。
  status 維持 PARTIAL。
