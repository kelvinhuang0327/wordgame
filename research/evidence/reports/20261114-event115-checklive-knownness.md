# Event 115 checklive provenance boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned build-1.368 `person.adday()` event-115 path calls `root.checklive(partnerId)` at `0x00B1E2F0`; a known miss branches to the event-117/138 continuation at `0x00B1E740`. The native field order and flying-person prefix are mapped by the shared root checklive analysis. `research/evidence/native-event115-personal-history-analysis.json` pins the call and continuation.

## Repair

`advanceNativeEvent113AfterPetGate` now consumes the status-aware checklive result. A known ineligible partner still follows the mapped miss branch. An explicitly unknown lifecycle field returns an unresolved continuation with the field name and does not infer an event-117/138 history or continue into event 118. Any known flying-person `set_live(false)` prefix remains applied before a later unknown field.

## Verification and limits

- `test/native-event113-scheduler.test.mjs`: 29 passed, 0 failed, including the new explicit-unknown-`isPet` regression and existing known dead/flying branches.
- Upstream `person.adday` RNG phase, later adday continuation, complete native histories beyond mapped boundaries, and controlled original-app behavior remain unresolved. Matrix row 19 remains `PARTIAL_MODELED`.
