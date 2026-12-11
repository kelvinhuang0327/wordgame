# Sect-master handover genuine PARTIAL 證據登記（Phase 13，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）、
Phase 6 的 event-148、Phase 7 的 main-peak、Phase 8 的
ui-observation、Phase 9 的 equipment soul-face、Phase 10 的
overview visual-revision、Phase 11 的 overview order 與 Phase 12
的 exile showask 登記：24 個 `genuine_partial` 中，本次選
gameplay model / roster / threshold 類（9 項）裡的
sect-master handover 一項。本文件只登記與驗證既有證據，不更改
任何 status、不宣稱缺口已關閉。登記進度：9/24（尚餘 15）。

| Key | PARTIAL token |
| --- | --- |
| `native_sect_master_handover` | `PARTIAL_STATIC_AND_PLAYABLE` |

## 可重跑查核

```sh
python3 scripts/verify_sect_master_handover_partial_evidence.py          # 人讀
python3 scripts/verify_sect_master_handover_partial_evidence.py --json   # 機器可讀
node --test test/replica-sect-master-handover-evidence.test.mjs
node --test test/native-sect-master-handover.test.mjs
```

## 登記結果（2026-12-11，基於 `main` b8d1764）

1. **引用證據存在，現值登記為 pin**：`evidence`
   （`research/evidence/native-sect-master-handover-analysis.json`，
   目前 SHA-256 `f0a4c47f…5f1`）與 analyzer
   （`scripts/analyze_native_sect_master_handover.py`，目前
   SHA-256 `95201691…253`）在 entry 內原無 pin，本次以測試
   鎖定現值為登記 pin：證據或 analyzer 日後變動而未重新登記
   會失敗。
2. **已映射 gate 內部一致**：證據報告仍登記 minimum age 15、
   30-row cap、cancel sentinel -1 與 sect history payload
   `[139, selectedPersonId]`；entry `verified` 仍明載
   `age >=15` 與 30-row cap。驗證腳本把這些設為硬性檢查。
3. **邊界紀錄內部一致**：entry `unresolved` 仍明載 static
   dictionary slot `+0x30` 身分、Dictionary enumeration
   order、row text/layout 與 `root.dayevent` follow-up；
   證據 `limitations` 仍明載 declaring type/identity、
   runtime enumeration order、row text/layout、dayevent
   follow-up 與原版 App 受控互動不可用；
   `downstream_dayevent_effects` 仍為 `unresolved`。
   驗證腳本把這些設為硬性檢查，避免未解邊界靜默消失。
4. **`source_hashes` 為 repo 外部來源，只登記不查核**：
   證據報告內的 UnityFramework / global-metadata /
   research-cache ISIL pin 指向已安裝原版 App 與本機研究
   快取，不在本 repo 內；驗證腳本只回報
   `external_not_in_repo`，不宣稱已驗證。
5. **Focused test 補跑**：2026-12-11 重跑
   `test/native-sect-master-handover.test.mjs`（1 test），
   結果見 PR 說明。此結果補充「當時紀錄」的時效，不關閉
   下列缺口。

## 仍未驗證（不因本次登記而改變）

- Static dictionary slot `+0x30` 的 declaring type/identity
  與 native Dictionary enumeration order 仍未解。
- Native row text/layout、原版 App 受控互動/render/save
  接受度、`root.dayevent` follow-up effects 與 handover
  year-cache refresh timing 均維持原狀態（U-0001 仍成立）。
  status 維持 PARTIAL。
