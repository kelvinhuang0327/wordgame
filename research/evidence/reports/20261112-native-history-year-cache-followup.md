# Native history year-cache follow-up

Date: 2026-11-12

## Finding

For personal event 93, the pinned writer stores `root.ints["year"]` in the history row and the pinned `infohistory.re` branch formats that saved year before `eventt930`. The prototype already carries the native year when available and prefers it over the local season label. A regression now covers a saved native year of 9 with a conflicting local label of year 8.

The existing year-capture analyzer had become stale: it still searched `advanceSeason` for a removed `runSeasonEvent` call and an obsolete direct ledger-sync call. It now checks the current refresh → xun increment → type-0 checkprot → explicit unresolved-dayevent boundary and confirms the prototype does not synthesize an unrecovered dayevent.

## Verification

- `python3 -B scripts/analyze_native_event93_personal_history.py`: PASS.
- `python3 -B scripts/analyze_native_history_year_capture.py`: PASS for events 19/20/74/97/105/106.
- Focused personal event-93 history formatter test: 1 passed, 87 skipped, 0 failed.

## Remaining limits

The original app's exact year-cache value at a live pill-use callback and controlled text/layout output remain unobserved. Other history event branches and full original-app parity remain open.
