# Event 118/119 checklive known-prefix handling

Date: 2026-11-14 (Asia/Taipei)

## Finding

The event-118 apprentice scan and event-119 selected-apprentice checks use the ordered `root.checklive` lifecycle gate. The local helper previously required a complete aggregate overview before calling it. That could suppress a known prefix: when `_fly` is known true but a later lifecycle field is unknown, native `root.checklive` first calls `person.set_live(false)` and returns ineligible without reading the later field.

The event-119 selection and branch are pinned in `research/evidence/native-event119-branch-analysis.json`; the lifecycle field order and flying-person side effect are mapped in `research/evidence/reports/20261114-native-lifecycle-flag-known-prefix.md`.

## Repair

Event 118 now checks each apprentice with `nativeCheckLiveWithKnownPrefix` in list order. Event 119 uses the same status-aware check for its first and second selected apprentices and its tag-20 partner. An unknown field records the selected person and field and stops that route; a known flying flag applies the native live-state side effect before later lifecycle fields are considered.

## Verification and limits

- `test/native-event113-scheduler.test.mjs`: 28 passed, 0 failed.
- New event-118 and event-119 regressions verify the known flying-prefix side effect with an incomplete later lifecycle snapshot.
- `node --check src/game.mjs`, `node --check test/native-event113-scheduler.test.mjs`, and `git diff --check`: PASS.
- Full suite and controlled original-app replay were not run; the original app is unavailable.

This repairs only the local checklive prefix at these mapped adday gates. Complete adday flow, Unity RNG order, creator side effects, and original-app behavior remain unresolved; matrix row 19 stays `PARTIAL_MODELED`.
