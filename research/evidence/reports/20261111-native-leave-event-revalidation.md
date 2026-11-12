# Native leave-event revalidation

Date: 2026-11-11 (Asia/Taipei)

## Analyzer refresh

The leave-event analyzer's pinned auto-recruitment report digest was stale after row 19's report regeneration. It now pins the current report hash. The event-71/event-87 personal-history analyzer's archive-projection assertion was updated to recognize the current event allowlist while retaining checks for the event-87 payload and `ieventt870` formatter binding.

- `npm run analyze:leave-event`: PASS; hash-pinned event 69/70/71 lifecycle and 71/72 callbacks, ten event-71 call sites and nine event-72 call sites.
- `python3 -B scripts/analyze_native_event71_personal_history.py`: PASS; event 71 two-segment formatter, event 87 one-segment formatter, target `0xAFE200`.
- `node --test test/game-event71.test.mjs test/native-history-display.test.mjs`: PASS, 113/113.

## Remaining scope

The supported dictionary-order model remains conditional on known import/repair chronology and no later mutations. Generated-person secondary fields, global Unity RNG parity, non-live and arbitrary in-session dictionary mutations, original-app prompt behavior, sect-history persistence/layout, and controlled original-app output remain unverified. Matrix row 20 remains `PARTIAL_MODELED`.
