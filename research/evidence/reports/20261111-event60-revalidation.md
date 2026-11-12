# Native event 60 revalidation

Date: 2026-11-11 (Asia/Taipei)

## Analyzer refresh

The event-60 expiry analyzer pinned an older `native-legacy-creation-analysis.json` digest. Its expected digest now matches the current row-19 generated evidence; the analyzer's native source anchors and scheduled event-60 dispatch checks remain intact.

- `npm run analyze:guest-event60-expiry`: PASS after refreshing the upstream evidence digest.
- `npm run analyze:guest-event60-history`: PASS; event-60 formatter and pre-redate year-cache order pinned.
- `node --test --name-pattern='guest event 60' test/game.test.mjs`: PASS, 5/5; 448 unrelated tests skipped.
- `node --test --name-pattern='event-60' test/native-history-display.test.mjs`: PASS, 1/1; 87 unrelated tests skipped.
- `node --test --name-pattern='event-60' test/ui.test.mjs`: PASS, 1/1; 129 unrelated tests skipped.

## Remaining scope

Static year-cache timing is mapped, but original-app annual-boundary output, Unity RNG seed/state and cross-system order, per-save enemy-list enumeration, live callback output, chronicle wrapping/click behavior, and overall gameplay parity remain unverified. Matrix row 25 remains `PARTIAL_MODELED`.
