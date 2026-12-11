# event-148 genuine PARTIAL 證據登記（Phase 6，2026-12-11）

承 `docs/replica-partials-classification.md`（Phase 5，U-0003）：
24 個 `genuine_partial` 中，本次選 gameplay model 類（9 項）裡
共用同一 analyzer 與同一證據報告的最小可驗證切口——event-148 兩項。
本文件只登記與驗證既有證據，不更改任何 status、不宣稱缺口已關閉。

| Key | PARTIAL token |
| --- | --- |
| `native_event148_history_analysis` | `PARTIAL_FIRST_D11_REACHING_VALUE` |
| `native_event148_threshold_audit` | `PARTIAL_D11_REACHING_VALUE_UNRESOLVED` |

## 可重跑查核

```sh
python3 scripts/verify_event148_partial_evidence.py          # 人讀
python3 scripts/verify_event148_partial_evidence.py --json   # 機器可讀
node --test test/replica-event148-evidence.test.mjs
node --test --test-name-pattern='event 148|event-148' test/game.test.mjs test/ui.test.mjs
```

## 登記結果（2026-12-11，基於 `main` 5468cc2）

1. **證據檔齊全**：兩項共用的
   `scripts/analyze_native_sect_history_event148.py` 與
   `research/evidence/native-sect-history-event148-analysis.json`
   均存在；報告 JSON 可解析，status 仍為
   `PASS_HASH_PINNED_EVENT148_WRITER_DISPATCH_FORMATTER_AND_THRESHOLD_AUDIT`
   且保留 `limitations` 段落（未解邊界未被靜默移除）。
2. **Hash pin 一致性（Phase 5 只驗存在，本次驗 hash）**：
   - `native_event148_threshold_audit` 的 `report_sha256`
     （`fd9559c1…f35ca`）與目前報告檔 SHA-256 **完全吻合**，
     即目前報告正是 threshold audit 所 pin 的版本。驗證腳本把
     此 pin 設為硬性檢查：報告日後再變動而未重新登記會失敗。
   - `native_event148_history_analysis` 的 `report_sha256`
     （`6faf4f31…75227`）與目前報告**不一致**：該 pin 對應較早的
     報告版本，屬已登記 drift（不回改 `replica-unknowns.md` 的
     歷史紀錄）。測試鎖定這組 recorded/current 值，進一步變動
     會觸發重新登記。
   - threshold audit 引用的 corrected prompt report
     `research/evidence/native-event81-113-prompt-analysis.json`
     存在，但目前 SHA-256（`d9d592ae…f90`）與記錄 pin
     （`5040dce9…445`）不一致，同列已登記 drift。
3. **Focused tests 補跑**：兩項紀錄的 `gameplay_tests` 均為
   `NOT_RUN`。2026-12-11 重跑既有 event-148 focused tests：
   `test/game.test.mjs` 的 save payload order 測試與
   `test/ui.test.mjs` 的 sect chronicle 渲染測試，2 pass / 0 fail。
   此結果補充「當時未跑」的時效，不關閉下列缺口。

## 仍未驗證（不因本次登記而改變）

- D11 compare-point threshold 的 reaching value 未解
  （`ENTRY_REGISTER_VALUE_UNRESOLVED_ON_OVER_APPROX_ROUTE`）；
  本地 D11 load 為 1/360，但 over-approx witness 路徑繞過該 load，
  不得把 1/360 或已撤回的 1/36000 當成 compare-point 門檻。
- adday trigger eligibility / RNG / effect producer 未實作
  （`gameplay_simulation: NOT_IMPLEMENTED`），未猜測門檻。
- 原版 App 受控對照（U-0001）與 first `MoveNext` timing 未驗證；
  兩項 status 維持 PARTIAL。
