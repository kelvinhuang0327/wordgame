# Cday high-realm lvup genuine PARTIAL 證據登記（Phase 19，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）與
Phase 6–18 的逐項登記：24 個 `genuine_partial` 中，本次選
gameplay model / roster / threshold 類（9 項）的
`cday_high_realm_lvup`。本文件只登記與驗證既有證據，
不更改任何 status、不宣稱缺口已關閉。
登記進度：15/24（尚餘 9）。

| Key | PARTIAL token |
| --- | --- |
| `cday_high_realm_lvup` | `NON_GUEST_HISTORY_RELATION_TAIL_PARTIAL` |

## 可重跑查核

```sh
python3 scripts/verify_cday_high_realm_lvup_partial_evidence.py
python3 scripts/verify_cday_high_realm_lvup_partial_evidence.py --json
node --test test/replica-cday-high-realm-lvup-evidence.test.mjs
node --test --test-name-pattern="advanceSeason applies the native cday high-realm forced lvup and early-return gates|native archive projects confirmed living-person scalars|death projection keeps native table record encodings" test/game.test.mjs test/native-archive-view.test.mjs
```

## 登記結果（2026-12-11，基於 `main` c1afd01）

1. **引用證據存在，現值登記為 pin**：`report`
   （`research/evidence/native-cday-high-realm-lvup-analysis.json`，
   目前 SHA-256 `f1553e03…db6`）、deadfly-gate 分析
   （`research/evidence/native-cday-high-realm-deadfly-gate-analysis.json`，
   目前 SHA-256 `6afed9e1…bc0`）與 analyzer
   （`scripts/analyze_native_high_realm_deadfly_gate.py`，目前
   SHA-256 `f325c56b…fc8`）以測試鎖定現值為登記 pin。
2. **歷史 source pin drift 已登記**：報告 `source_pins` 內的
   deadfly 分析 pin（`618cc78a…654`）、analyzer pin
   （`d4c314a5…757`）與 person-death 分析 pin
   （`a97d1c4f…8b`，目前 `f5960060…8b`）皆與目前 hash 不一致，
   屬後續增補造成的歷史 pin drift。本次不改寫報告，只由驗證
   腳本回報 `pin_matches_current=false` 並由測試鎖定兩側值。
3. **外部 pin 內部相符**：entry 的
   `installed_unityframework_sha256` / `rea_metadata_sha256`
   與報告 `target` 的 UnityFramework / metadata pin 一致，
   驗證腳本設為硬性檢查；兩者指向已安裝原版 App，本身只登記
   不查核。報告 ISIL `source_pins` 指向本機研究快取，同樣只
   登記不查核（`external_not_in_repo`）。
4. **邊界紀錄內部一致**：entry `limitations` 仍明載 non-guest
   ascension history/relationship events partial、controlled
   original-app gameplay comparison 與 regenerated `.sa` reload
   acceptance 未驗證；guest early return、non-guest
   `Random.Range(7,14)` tianti draw、tianti<10 deadfly 門檻與
   lvuptime 清除位址 `0x00B43B0C`（`STR W31, [X19 + 0x168]`）
   仍如紀錄，皆設為硬性檢查。
5. **Focused tests 補跑**：2026-12-11 重跑 entry 登記的三個
   focused tests（cday high-realm forced lvup、archive living-
   person scalars、death projection encodings），結果見 PR 說明。
   不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- Non-guest ascension history/relationship events、incomplete
  apprentice / legacy / equipment data 下的 deadfly 效果仍
  partial；REA metadata registration linking 仍受 Mach-O chained
  fixup decoder 限制。
- Controlled original-app gameplay comparison、regenerated `.sa`
  reload acceptance 維持原狀態（U-0001 仍成立）。
  status 維持 PARTIAL。
