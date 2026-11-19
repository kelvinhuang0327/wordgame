# Repeated same-ID death archive cycles

Date: 2026-11-13 (Asia/Taipei)

## Finding

The native save evidence describes queued dead-person rows as append-only snapshots that are written before the transient death queue is cleared. The ZIP UI regression already covered one successful flush, queue clearing, and a second export with no new changes.

## Verification added

A focused archive-projection regression now starts from an imported live row, projects and flushes one death snapshot, uses that archive as the next save baseline, restores the same ID to the live table, and queues a later death. It verifies that the old snapshot is retained, one new snapshot is appended with the later age, both rows keep JSON-string record encodings, and both survive the native directory codec round-trip. The original input archive remains unchanged.

## Verification

- `node --test --test-reporter=spec test/native-archive-view.test.mjs`: PASS, 68/68.
- `node --test --test-reporter=spec test/native-archive-ui.test.mjs`: PASS, 11/11; covers successful ZIP flush, preservation after failures, and no-op re-export.
- `node --check test/native-archive-view.test.mjs`: PASS.
- `git diff --check`: PASS.

No product source change was needed for this local cycle. The regression exercises the prototype projector and codec; the native app's actual revive/death callback order, repeated runtime flush behavior, and acceptance of exported saves remain unverified. Rows 6 and 15 remain partial.
