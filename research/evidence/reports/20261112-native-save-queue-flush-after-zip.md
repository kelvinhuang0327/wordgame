# Flush native save queues after a successful ZIP export

Date: 2026-11-12 (Asia/Taipei)

## Finding

The native save coroutine appends pending dead-person snapshots and queued face rows to their archive tables, writes the files, then clears the corresponding runtime lists. The prototype ZIP path previously generated those rows but retained the queues and kept the old IndexedDB archive as its baseline. Re-exporting could append the same queued rows again; a later death or face update for the same person could also be collapsed with the still-pending prior entry.

## Repair

After the native ZIP endpoint returns a valid archive and the download is initiated, the client now persists the projected table archive together with a game snapshot whose exported death and face queue prefixes are consumed. It clears `nativeFaceSaveQueued` for people whose last queued face was flushed. The ZIP operation pauses the main loop and blocks concurrent UI actions during this save transition.

If the server export or IndexedDB persistence fails, the existing archive baseline and game queues remain pending. The JSON archive download remains a read-only projection and does not consume queues.

## Evidence and verification

- `research/evidence/native-person-death-analysis.json` pins the dead-person writer's queue deduplication, row append, and `List<Int32>.Clear` after writing.
- `research/evidence/reports/20261110-native-face-save-queue-order.md` pins the face writer's append and clear-after-write behavior.
- `test/native-archive-ui.test.mjs` verifies that a failed server request and an aborted IndexedDB transaction preserve both queues and the prior archive baseline; a successful ZIP persists the projected archive, clears both queues and the face marker; and a second ZIP without new changes does not append duplicate death or face rows.
- `node --test --test-reporter=spec test/native-archive-ui.test.mjs`: PASS, 11/11.
- `node --check src/main.mjs`, `node --check test/native-archive-ui.test.mjs`, and `git diff --check`: PASS.

The generated ZIP has not been loaded by the original 1.368 build-4 app. This local flush lifecycle does not establish native acceptance, save/reload parity, or any unmodeled queue writer. Rows 6 and 15 remain partial.
