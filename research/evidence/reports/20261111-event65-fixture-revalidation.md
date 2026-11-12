# Native event 65 fixture revalidation

Date: 2026-11-11 (Asia/Taipei)

## Finding and correction

The event-65 test fixture claimed complete relationship state while omitting the knownness markers for `par0` and `enemy0`. Those two flags are now explicit in the shared fixture. The strict save validator and product behavior were not changed.

## Verification

- `node --test test/native-event65-expiry.test.mjs`: PASS, 13/13.
- `node --test --name-pattern='event-65' test/native-save-import.test.mjs`: PASS, 2/2; 59 unrelated tests skipped.
- `python3 -B scripts/analyze_native_history_text_resources.py`: PASS; 198 event-text candidates across 82 known IDs.
- Direct SHA-256 comparison of all six sources listed in `native-guest-event65-expiry-analysis.json`: PASS.
- `node --check test/native-event65-expiry.test.mjs`: PASS.

## Remaining scope

The supported persons0 order remains conditional on known import/repair chronology and no later dictionary mutation. Non-live imports, arbitrary in-session mutations, Unity RNG seed/state and cross-system order, native missing-localization behavior, original-app rendering, and controlled runtime comparison remain unverified. Matrix row 27 remains `PARTIAL_MODELED`.
