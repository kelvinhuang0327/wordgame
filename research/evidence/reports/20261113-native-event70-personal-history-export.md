# Native event 70 personal history and archive export

## Finding

The build 1.368/4 event-70 writer evidence records `[0, 70, candidateId, sourceId]` before `person.addhistory`, which replaces index 0 with `root.ints['year']`. The serialized personal row is `[historyPersonId, nativeYear, 70, candidateId, sourceId]`, owned by `sourceId`. The local producer already captured the native year separately, but its formatter input stayed hard-coded to zero, and it did not assign an ordering token or project event 70 to `persons_log`.

## Changes

- Event 70 personal history now uses the captured root year in `[year, 70, candidateId, sourceId]` and receives a unique local history sequence.
- Save validation requires the native input year to match the captured year and rejects same-person candidate/source pairs. A narrow current-save migration repairs only the exact old zero-year payload when the separately captured year and every event/person ID agree; inconsistent records remain invalid and the source save object is not mutated.
- Native archive projection exports `[sourceId, year, 70, candidateId, sourceId]` in sequence order, rejects owner/payload mismatches, and relies on the confirmed decoder/renderer path. The original archive remains immutable.
- The event-70 result now reports the actual personal-history input and no longer labels the now-mapped personal year/text path as unresolved.

## Verification

- `node --test --test-reporter=spec test/game-event71.test.mjs` — 26/26 passed.
- `node --test --test-reporter=spec test/native-archive-view.test.mjs` — 72/72 passed, including ordered event-70 export, personal rendering, imported-record validation, and native-directory codec round trip.
- Focused `test/game.test.mjs` migration selection — both matching event-47/48/49 and event-70 current-save migrations passed.
- JavaScript syntax checks and `git diff --check` passed.
- The event-70 history analyzer pin now follows the current writer report hash `2c8b83d0e9534c27505d65e4a3ac7cae442e4e4f41de6a3d44b17bae151b3f87`; the event-70 personal-history analyzer also pins the regenerated history report (`c0754a4a…`) and current generated resource-candidate module (`8798464a…`). The module changes add event-57 and event-147 candidates; event-70 candidate rows are unchanged.
- `python3 -B scripts/analyze_native_doevent_71_72.py`, `analyze_native_event70_history.py`, `analyze_native_event70_personal_history.py`, and `analyze_native_event70_year_cache_order.py` — PASS.
- `python3 -B scripts/analyze_native_event72_birth_choice_tail.py` — PASS after refreshing its shared writer-report pin.
- `python3 -B scripts/analyze_native_history_text_resources.py` — PASS; regenerated 205 resource candidates across 84 event IDs and retained the existing event-70 candidates.

## Remaining acceptance gap

These checks establish local producer, migration, display, and archive-codec behavior against the checked-in writer/formatter analysis. They do not replace a controlled build 1.368 app save/reload comparison, which remains unavailable. Matrix rows 15 and 20 remain `PARTIAL_MODELED`; the refreshed analyzer chain does not establish native save acceptance or visual parity.
