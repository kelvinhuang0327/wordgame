# Native event 55 fixture revalidation

Date: 2026-11-11 (Asia/Taipei)

## Findings and correction

The current hash-pinned event-55 analyzer passes. A focused test run exposed save-validity fixtures that claimed complete native relationships without marking `par0` and `enemy0` as known. The affected test records now state those knownness flags explicitly. The product validator and event behavior were not weakened or changed.

## Verification

- `npm run analyze:guest-event55-expiry`: PASS; hash-pinned friend selection, persons0 scan, filters, strict thresholds, and shared gift path.
- `node --test --test-name-pattern='event 55' test/game.test.mjs`: PASS, 9/9; 444 unrelated tests skipped.
- `node --test --test-name-pattern='event-55' test/native-save-import.test.mjs`: PASS, 2/2; 59 unrelated tests skipped.
- `node --test --test-name-pattern='event-55' test/native-history-display.test.mjs`: PASS, 1/1; 87 unrelated tests skipped.
- `node --check test/game.test.mjs`: PASS.

## Remaining scope

Dictionary slot-order parity remains conditional on known import and repair chronology without later mutation. Non-live rows, arbitrary in-session dictionary changes, Unity global RNG state/call order, controlled original-app behavior, rendered-history comparison, and full gameplay equivalence remain unverified. Matrix row 21 remains `PARTIAL_MODELED`.
