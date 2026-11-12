# UI navigation test isolation follow-up

Date: 2026-11-05

## Finding

The primary-tabs test depended on whichever save and in-memory game state the preceding UI test left behind. In the full UI suite, it therefore inspected a fresh native game while expecting resource labels from the older demo fixture. Running the test by itself exposed a second stale assertion: it required the event sidebar class to equal `event-sidebar`, although native history adds the supported `event-sidebar--native` modifier.

## Change

`test/ui.test.mjs` now reloads a fixed saved-game fixture before the primary-tabs assertions and restores the previous save after the test. The sidebar assertion accepts the base class with its native modifier.

No product source was changed in this increment.

## Verification

- Focused primary-tabs test: 1 passed, 0 failed.
- Full UI test file: 121 passed, 0 failed.
- Full Node test suite: 919 passed, 0 failed, cancelled, or skipped.
- Runtime: Node v20.19.5.
- `test/ui.test.mjs` SHA-256: `b54b830963e97473016b5e98fc02e4b82c1184490f95c40d0f56c63310ac9457`.

## Boundary

This closes a test-isolation defect only. Primary UI/navigation remains partial: unobserved screens, disabled-control rules, scene bindings, controlled original-app interaction, and pixel parity remain open.
