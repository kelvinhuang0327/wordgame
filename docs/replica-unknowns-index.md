# replica-unknowns 索引與拆解（Phase 4，2026-12-10）

根目錄 `replica-unknowns.md` 是副檔名為 `.md`、內容實為 JSON 的證據彙整檔
（2,405,147 bytes、39,936 行）。本文件只做索引與拆解，不搬移、不改名、
不重寫該檔；登記格式沿用 `docs/replica-unknowns-template.md`。

## 結構盤點（2026-12-10 直接解析）

- Top-level keys：212 個；其中 `native_*` 142 個，其餘多為
  `focused_*` / `current_*` / `full_*` / `latest_*` 驗證紀錄。
- 帶 `status` 欄位的項目分類：132 個以 `PASS` 開頭且不含 `PARTIAL`；
  43 個 status 含 `PARTIAL`；30 個無 status 欄位（多為 metadata，
  如 `target`、`checks`、`matrix_shape`）；另有少數
  `TIMED_OUT` / `FAILED_NO_EVIDENCE` / `INFERRED_*_UNRESOLVED`。
- Matrix：27 列 × 7 欄；evidence references 1,559（unique 683），
  missing references 0。
- 頂層 `status` 明載：`FULL_SUITE_NOT_RUN`、`ORIGINAL_APP_UNVERIFIED`、
  `ROW27_REMAINS_PARTIAL`；`complete_original_gameplay_equivalence` 為
  `false`，`overall_gameplay_equivalence` 為 `NOT_ESTABLISHED`。
- 檔案內 `checked_at` 為 2026-11-11，內容時效以該日期為準，
  不是 2026-12-10 的即時狀態。

## 可追蹤項目（依 template 登記）

### U-0001 原版 App 輸入/輸出對照未執行

- 領域：等價驗證
- 狀態：unknown
- 問題：受控的原版 gameplay input/output comparison 尚未執行
  （`not_verified.original_app_input_output_comparison`），既有觀察
  為 screenshot-only。
- 現有證據：`replica-unknowns.md` 頂層 `status` 與 `not_verified`。
- 下一步查核：在不污染原版存檔的前提下設計受控對照，並記錄
  前後 SHA-256；未完成前不得宣稱完整等價。
- 相關測試：尚無（屬原版 App 操作，非本 repo 測試）。
- 最後更新：2026-12-10

### U-0002 Matrix row 27 仍為 partial

- 領域：等價驗證
- 狀態：partial
- 問題：27 列 matrix 中 row 27 尚未完成（`ROW27_REMAINS_PARTIAL`）。
- 現有證據：`replica-unknowns.md` 頂層 `status`、`matrix_shape`。
- 下一步查核：先定位 row 27 對應行為與缺口證據，再逐項補齊，
  不以其他列的 PASS 推論本列。
- 相關測試：待 row 27 主題確認後對應 `test/*.test.mjs`。
- 最後更新：2026-12-10

### U-0003 43 個含 PARTIAL 的項目待逐項收斂

- 領域：跨領域（face route、championship、visual parity 等）
- 狀態：partial
- 問題：下列 top-level keys 的 status 含 `PARTIAL`，代表已有部分
  證據但未完全驗證；每項應依 template 拆成單一問題逐項登記，
  不要批次改狀態。
- 現有證據：各 key 內的 `status` 與其 evidence references。
- 下一步查核：依下表逐項確認缺口是「缺證據」還是「缺實作」，
  分別排入 research 或 app 任務（邊界見
  `docs/app-research-boundary.md`）。
- 相關測試：各 key 的 `focused_checks`（如有）所列指令。
- Phase 5 分類（2026-12-10）：43 項已逐項分類為彙總快照 4、
  僅 matrix row partial 15、真正 partial 24，見
  `docs/replica-partials-classification.md`（含補證據登記；
  分類器 `scripts/classify_replica_partials.py`）。
- 最後更新：2026-12-10

| Top-level key | 狀態 |
| --- | --- |
| `latest_incremental_validation` | partial |
| `previous_incremental_validation` | partial |
| `native_person_adday_creation_route` | partial |
| `latest_evidence_increment` | partial |
| `native_championship_master_eligibility` | partial |
| `championship_candidate_flow` | partial |
| `native_main_peak_upgrade` | partial |
| `current_working_tree_change` | partial |
| `native_equipment_soul_face_display` | partial |
| `cday_high_realm_lvup` | partial |
| `native_ui_observation_20261029` | partial |
| `native_live_ui_bundle_equivalence_20261029_followup` | partial |
| `native_exile_confirmation_ui_implementation_20261029` | partial |
| `native_exile_shared_showask_ui_observation_20261029` | partial |
| `native_sect_master_handover` | partial |
| `native_event81_113_prompts` | partial |
| `native_person_adday_missing_face_route` | partial |
| `native_root_loadgame_face_restore_route` | partial |
| `native_disstartgame_founder_face_route` | partial |
| `native_person_adday_existing_face_requeue` | partial |
| `prototype_native_overview_order_20261101` | partial |
| `prototype_native_overview_visual_revision_20261101` | partial |
| `native_event148_history_analysis` | partial |
| `native_event148_threshold_audit` | partial |
| `native_adday_partner_face_inheritance_refinement` | partial |
| `native_adday_no_partner_gate_analysis_20261101` | partial |
| `native_work_cwtime_missing_speed` | partial |
| `native_ordered_face_save_queue_validation` | partial |
| `native_persons_dictionary_insertion_chronology_20261111` | partial |
| `native_workshop_xun_affordability_precision_20261111` | partial |
| `native_live_person_family_projection_20261111` | partial |
| `native_relationship_list_archive_projection_20261111` | partial |
| `native_book_writer_archive_projection_20261111` | partial |
| `native_flag_addflag_dirty_projection_20261111` | partial |
| `native_person_setter_dirty_projection_20261111` | partial |
| `native_sparse_repair_flags_20261111` | partial |
| `native_sparse_repair_effect_vectors_20261111` | partial |
| `native_sparse_repair_face_roundtrip_20261111` | partial |
| `native_event64_checkprot_validation_20261111` | partial |
| `native_sparse_repair_history_projection_20261111` | partial |
| `native_sparse_repair_equipment_projection_20261111` | partial |
| `native_sparse_repair_face_custom_lists_20261111` | partial |
| `native_sparse_repair_history_cache_20261111` | partial |

### U-0004 少數 timeout / 無證據項目

- 領域：研究工具鏈
- 狀態：unknown
- 問題：個別項目 status 為 `TIMED_OUT`、`CLIENT_TIMEOUT_NO_RESULT_NOT_RETRIED`
  或 `FAILED_NO_EVIDENCE`，結論未建立，且依紀錄未自動重試。
- 現有證據：對應 top-level keys 的 `status` 欄位。
- 下一步查核：重跑前先確認工具鏈版本與逾時原因，單項重跑、
  不批次重跑，避免重複長時間等待。
- 相關測試：尚無。
- 最後更新：2026-12-10

## 維護規則

1. 新增證據時優先在新文件依 template 登記，不要直接手改
   `replica-unknowns.md` 的既有紀錄；若必須更新該檔，同步更新
   本索引的計數與日期。
2. 狀態由 partial 改為 verified 時，附可重跑的查核指令或測試名稱。
3. 本索引的計數是 2026-12-10 解析當下 `main` 版本的快照；
   引用時註明日期，不要當成即時狀態。
