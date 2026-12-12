# replica-unknowns 43 個 PARTIAL 逐項分類（Phase 5，2026-12-10）

承 `docs/replica-unknowns-index.md` 的 U-0003。本文件只做分類與證據
登記，不搬移、不改名、不重寫 `replica-unknowns.md`，也不批次更改
任何 status。分類可重跑：

```sh
python3 scripts/classify_replica_partials.py          # 人讀表格
python3 scripts/classify_replica_partials.py --json   # 機器可讀
node --test test/replica-partials-classification.test.mjs
```

2026-12-12 起：`replica-unknowns.md` 所有 entry（含全部 43 個 PARTIAL）
引用的 repo 檔案，由 `test/replica-unknowns-references.test.mjs` 一次
檢查是否存在。不再為單一 PARTIAL 項目新增專屬 verifier；要推進某一項，
請直接補實作或原版驗證。

## 分類規則與統計（2026-12-10 解析 `main` 快照）

| 類別 | 數量 | 判定 | 意義 |
| --- | ---: | --- | --- |
| `aggregate_snapshot` | 4 | key 為 latest/previous/current 彙總紀錄 | 重述底層項目，不是獨立缺口；收斂時以底層項目為準，不要重複計數 |
| `row_partial_only` | 15 | 唯一 PARTIAL token 是 `ROW<n>_REMAIN(S)_PARTIAL` | 該項自身查核已 PASS，只是所屬 matrix row 仍 partial；缺口在 row 的其他面向（多為原版 App 未驗證） |
| `genuine_partial` | 24 | PARTIAL token 描述項目本身 | 真正的 partial model / 覆蓋 / 視覺等價缺口，需逐項補證據或實作 |
| 合計 | 43 | status 含 `PARTIAL` 的 top-level keys | 與 Phase 4 索引計數一致 |

`genuine_partial` 依缺口性質再分（人工判讀，供排程分工）：

- **face route / queue（8）**：`native_person_adday_creation_route`、
  `native_event81_113_prompts`、`native_person_adday_missing_face_route`、
  `native_root_loadgame_face_restore_route`、
  `native_disstartgame_founder_face_route`、
  `native_person_adday_existing_face_requeue`、
  `native_adday_partner_face_inheritance_refinement`、
  `native_ordered_face_save_queue_validation`。共同缺口：missing/null
  face vector、queue flush/reload、原版存檔接受度未驗證。
  Phase 14（2026-12-11）已就其中
  `native_person_adday_missing_face_route` 一項登記九個
  parent-gate 位址 hash-pin 驗證與 focused tests 補跑，見
  `replica-adday-missing-face-evidence`（已退役，見 git 歷史）（status 不變，
  malformed vector / loadgame queue / RNG parity 仍未驗證；
  entry 歷史 report pin 已登記 drift；genuine_partial 登記
  進度 10/24，尚餘 14）。Phase 15（2026-12-11）再就其中
  `native_root_loadgame_face_restore_route` 一項登記六個
  callsite 位址 hash-pin 驗證與 focused tests 補跑，見
  `replica-loadgame-face-restore-evidence`（已退役，見 git 歷史）（status
  不變，null/missing-key / queue flush-reload / 原版接受度
  仍未驗證；entry 歷史 report pin 已登記 drift；
  genuine_partial 登記進度 11/24，尚餘 13）。Phase 16
  （2026-12-11）再就其中
  `native_disstartgame_founder_face_route` 一項登記兩個
  callsite 位址 hash-pin 驗證與 focused test 補跑，見
  `replica-disstartgame-founder-face-evidence`（已退役，見 git 歷史）（status
  不變，founder vector 來源 / missing-null lookup / queue
  flush-reload 仍未驗證；entry 歷史 report pin 已登記 drift；
  genuine_partial 登記進度 12/24，尚餘 12）。Phase 17
  （2026-12-11）再就其中
  `native_person_adday_existing_face_requeue` 一項登記四條
  route 位址 hash-pin 驗證與 focused tests 補跑，見
  `replica-adday-existing-face-requeue-evidence`（已退役，見 git 歷史）（status
  不變，null/missing queue payload / order-multiplicity /
  flush-reload 仍未建模；entry 歷史 report pin 已登記 drift；
  entry `person.adday()` 與報告 `person.addday()` 拼寫差異
  如實登記；genuine_partial 登記進度 13/24，尚餘 11）。
- **UI / visual / 原版 runtime（7）**：
  `native_equipment_soul_face_display`、`native_ui_observation_20261029`、
  `native_live_ui_bundle_equivalence_20261029_followup`、
  `native_exile_confirmation_ui_implementation_20261029`、
  `native_exile_shared_showask_ui_observation_20261029`、
  `prototype_native_overview_order_20261101`、
  `prototype_native_overview_visual_revision_20261101`。共同缺口：
  需受控原版 App 操作/同存檔對照，本 repo 測試無法單獨關閉。
  Phase 8（2026-12-11）已就其中 `native_ui_observation_20261029`
  一項登記三組證據 hash-pin 驗證與 focused test 補跑，見
  `replica-ui-observation-evidence`（已退役，見 git 歷史）（status 不變，money
  trend arrow caller 仍未解）。Phase 9（2026-12-11）再就其中
  `native_equipment_soul_face_display` 一項登記報告 hash-pin
  驗證與 focused tests 補跑，見
  `replica-equipment-soul-face-evidence`（已退役，見 git 歷史）（status 不變，
  pixel parity 仍未驗證；報告歷史 source pin 已登記 drift）。
  Phase 10（2026-12-11）再就其中
  `prototype_native_overview_visual_revision_20261101` 一項登記
  五組截圖 hash-pin 驗證與 focused tests 補跑，見
  `replica-overview-visual-revision-evidence`（已退役，見 git 歷史）（status
  不變，full gameplay / pixel parity 仍未驗證；歷史 source pin
  已登記 drift）。Phase 11（2026-12-11）再就其中
  `prototype_native_overview_order_20261101` 一項登記三組截圖
  hash-pin 驗證與 focused tests 補跑，見
  `replica-overview-order-evidence`（已退役，見 git 歷史）（status 不變，
  same-save / block0 位置仍未驗證；歷史 source pin 已登記
  drift；genuine_partial 登記進度 7/24，尚餘 17）。
  Phase 12（2026-12-11）再就其中
  `native_exile_shared_showask_ui_observation_20261029` 一項
  登記截圖 hash-pin 驗證與 focused tests 補跑，見
  `replica-exile-showask-evidence`（已退役，見 git 歷史）（status 不變，
  exile-specific live behavior 仍未觸發；UnityFramework pin
  為 repo 外部二進位只登記不查核；genuine_partial 登記
  進度 8/24，尚餘 16）。
- **gameplay model / roster / threshold（9）**：
  `native_championship_master_eligibility`、`championship_candidate_flow`、
  `native_main_peak_upgrade`、`cday_high_realm_lvup`、
  `native_sect_master_handover`、`native_event148_history_analysis`、
  `native_event148_threshold_audit`、
  `native_adday_no_partner_gate_analysis_20261101`、
  `native_persons_dictionary_insertion_chronology_20261111`。共同缺口：
  roster 列舉、門檻 reaching value、non-live/in-session 範圍等模型邊界。
  Phase 6（2026-12-11）已就其中 event-148 兩項登記 hash-pin 驗證
  與 focused tests 補跑，見 `replica-event148-evidence`（已退役，見 git 歷史）
  （status 不變，D11 reaching value 仍未解）。Phase 7（2026-12-11）
  再就 `native_main_peak_upgrade` 一項登記三組證據 hash-pin 驗證
  與 focused tests 補跑，見 `replica-main-peak-evidence`（已退役，見 git 歷史）
  （status 不變，原版 App 對照仍 NOT RUN）。Phase 13（2026-12-11）
  再就其中 `native_sect_master_handover` 一項登記證據/analyzer
  hash-pin 驗證與 focused test 補跑，見
  `replica-sect-master-handover-evidence`（已退役，見 git 歷史）（status 不變，
  dictionary slot 身分/enumeration order/dayevent 仍未解；
  `source_hashes` 為 repo 外部來源只登記不查核；
  genuine_partial 登記進度 9/24，尚餘 15）。Phase 18
  （2026-12-11）再就其中 `championship_candidate_flow` 一項
  登記 report/analyzer hash-pin、prize-selector dependency pin
  相符驗證與 focused tests 補跑，見
  `replica-championship-candidate-flow-evidence`（已退役，見 git 歷史）（status
  不變，candidate field completeness / Unity RNG parity /
  setjobbts roster 仍未解；entry 歷史 report pin 已登記 drift；
  genuine_partial 登記進度 14/24，尚餘 10）。Phase 19
  （2026-12-11）再就其中 `cday_high_realm_lvup` 一項登記
  report/deadfly 分析/analyzer hash-pin、外部 pin 相符驗證與
  focused tests 補跑，見
  `replica-cday-high-realm-lvup-evidence`（已退役，見 git 歷史）（status 不變，
  non-guest history/relationship tail / 原版對照 / `.sa` reload
  仍未解；報告歷史 source pin 已登記 drift；
  genuine_partial 登記進度 15/24，尚餘 9）。

## 補證據登記（2026-12-10，可驗證子集）

以下登記只補「目前可重跑查核」的證據，不改變任何項目 status，
也不宣稱原版等價（U-0001 仍成立）：

1. **全套測試已重跑**：43 項中 13 項 status 含 `FULL_SUITE_NOT_RUN`。
   2026-12-10 在 `main`（`9f88799`）執行 `npm test`：
   1154 tests、1147 pass、7 skipped、0 fail。此結果 supersede
   「當時未跑全套」的紀錄時效，但不關閉各項的原版未驗證缺口。
2. **證據報告連結完整**：43 項中 29 項有 `report` 欄位，29/29
   指向的檔案在 repo 內存在（分類器 `--json` 的 `report_exists`，
   並由測試把關）。
3. **分類本身可重跑把關**：`test/replica-partials-classification.test.mjs`
   鎖定 43 = 4 + 15 + 24；`replica-unknowns.md` 日後增刪 PARTIAL
   項目時測試會失敗，提醒同步更新本文件與索引計數。
4. **仍未驗證（不因本次登記而改變）**：43 項中 22 項 status 含
   `ORIGINAL_APP` 且 `UNVERIFIED`；原版 App 受控對照、generated
   `.sa` 接受度、queue flush/reload、pixel parity 均維持原狀態。

## 逐項清單

下表由 `python3 scripts/classify_replica_partials.py` 產生
（2026-12-10）；引用時註明日期，不要當成即時狀態。

<!-- 表格由分類器產生，更新時整表重貼 -->
| --- | --- | --- |
| `latest_incremental_validation` | aggregate_snapshot | `ROW15_REMAINS_PARTIAL` |
| `previous_incremental_validation` | aggregate_snapshot | `ROW15_REMAINS_PARTIAL` |
| `native_person_adday_creation_route` | genuine_partial | `PARTIAL_GAMEPLAY_INTEGRATION_ON_HASH_PINNED_ROUTE` |
| `latest_evidence_increment` | aggregate_snapshot | `ROW15_REMAINS_PARTIAL` |
| `native_championship_master_eligibility` | genuine_partial | `PARTIAL_NATIVE_ROSTER_COVERAGE` |
| `championship_candidate_flow` | genuine_partial | `PASS_HASH_PINNED_DISCHAMPION_ROUTES_MASTER_APPEND_AND_PARTIAL_CDAY_LVUPSRATE_INTEGRATION` |
| `native_main_peak_upgrade` | genuine_partial | `PASS_HASH_PINNED_PARTIAL_MODEL` |
| `current_working_tree_change` | aggregate_snapshot | `PARTIAL_ADDAY_FACE_CALLERS_REMAIN` |
| `native_equipment_soul_face_display` | genuine_partial | `PARTIAL_VISUAL_PARITY` |
| `cday_high_realm_lvup` | genuine_partial | `NON_GUEST_HISTORY_RELATION_TAIL_PARTIAL` |
| `native_ui_observation_20261029` | genuine_partial | `PARTIAL_UI_COVERAGE` |
| `native_live_ui_bundle_equivalence_20261029_followup` | genuine_partial | `PARTIAL_SCREEN_COVERAGE` |
| `native_exile_confirmation_ui_implementation_20261029` | genuine_partial | `PARTIAL_ORIGINAL_RUNTIME_UI` |
| `native_exile_shared_showask_ui_observation_20261029` | genuine_partial | `PARTIAL_EXILE_SPECIFIC_LIVE_BEHAVIOR` |
| `native_sect_master_handover` | genuine_partial | `PARTIAL_STATIC_AND_PLAYABLE` |
| `native_event81_113_prompts` | genuine_partial | `PARTIAL_ADDAY_MISSING_FACE_ROUTE` |
| `native_person_adday_missing_face_route` | genuine_partial | `PARTIAL_MODEL_ON_HASH_PINNED_PERSONSFACE_PARENT_GATES` |
| `native_root_loadgame_face_restore_route` | genuine_partial | `PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE` |
| `native_disstartgame_founder_face_route` | genuine_partial | `PARTIAL_MODEL_ON_HASH_PINNED_CALLSITE` |
| `native_person_adday_existing_face_requeue` | genuine_partial | `PARTIAL_ARCHIVE_EQUIVALENT_MODEL` |
| `prototype_native_overview_order_20261101` | genuine_partial | `PARTIAL_SAME_SAVE_AND_BLOCK0_POSITION_UNVERIFIED` |
| `prototype_native_overview_visual_revision_20261101` | genuine_partial | `PARTIAL_FULL_GAMEPLAY_AND_PIXEL_PARITY` |
| `native_event148_history_analysis` | genuine_partial | `PARTIAL_FIRST_D11_REACHING_VALUE` |
| `native_event148_threshold_audit` | genuine_partial | `PARTIAL_D11_REACHING_VALUE_UNRESOLVED` |
| `native_adday_partner_face_inheritance_refinement` | genuine_partial | `PARTIAL_PROTOTYPE_PARTNER_CHILD_ROUTE_INTEGRATED` |
| `native_adday_no_partner_gate_analysis_20261101` | genuine_partial | `OTHER_ROUTES_PARTIAL` |
| `native_work_cwtime_missing_speed` | row_partial_only | `ROW10_REMAINS_PARTIAL` |
| `native_ordered_face_save_queue_validation` | genuine_partial | `PARTIAL_ADDAY_FACE_CALLERS_REMAIN` |
| `native_persons_dictionary_insertion_chronology_20261111` | genuine_partial | `PARTIAL_NONLIVE_AND_IN_SESSION_MUTATION_SCOPE` |
| `native_workshop_xun_affordability_precision_20261111` | row_partial_only | `ROW10_REMAINS_PARTIAL` |
| `native_live_person_family_projection_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_relationship_list_archive_projection_20261111` | row_partial_only | `ROW13_ROW15_REMAIN_PARTIAL` |
| `native_book_writer_archive_projection_20261111` | row_partial_only | `ROW15_ROW17_REMAIN_PARTIAL` |
| `native_flag_addflag_dirty_projection_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_person_setter_dirty_projection_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_sparse_repair_flags_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_sparse_repair_effect_vectors_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_sparse_repair_face_roundtrip_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_event64_checkprot_validation_20261111` | row_partial_only | `ROW14_REMAINS_PARTIAL` |
| `native_sparse_repair_history_projection_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_sparse_repair_equipment_projection_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_sparse_repair_face_custom_lists_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
| `native_sparse_repair_history_cache_20261111` | row_partial_only | `ROW15_REMAINS_PARTIAL` |
