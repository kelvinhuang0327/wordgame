# Sparse native-load repair: current-tree verification

Date: 2026-11-10 (Asia/Taipei)

## Change and scope

The native-save import path now stages the hash-pinned `root.loadgame` missing-ID repair: for supported all-live sparse imports it creates the mapped `root.creatperson(type=3, level=1)` placeholder, rekeys it to the missing ID, preserves the resulting dictionary slot order, and commits the staged RNG state only after the accepted import is persisted. Unsupported source rows and tampered repair plans fail closed.

The event-55 dense-import test fixture now explicitly supplies `fly: false` for every imported person. The shared event-56/event-58 fixture does the same. The native roster-order proof intentionally rejects snapshots whose `fly` state is unknown, so those fields are part of the fixture's claimed native completeness.

## Verification

- `node --test --test-reporter=dot test/native-save-import.test.mjs`: pass, 49 tests.
- `node --test --test-reporter=spec --test-name-pattern='previews a native save before replacing the browser save and then imports it' test/ui.test.mjs`: pass, 1 selected test; 123 skipped by name filter.
- `node --test --test-reporter=spec --test-name-pattern='advanceSeason dispatches event 55 with its xun-start persons0 candidate roster' test/game.test.mjs`: pass, 1 selected test; 411 skipped by name filter.
- `node --test --test-reporter=dot --test-name-pattern='event 58|event 56' test/game.test.mjs`: pass.
- `node --test --test-reporter=spec test/*.test.mjs`: pass, 996 tests, 0 failures, 0 skipped.

## Limits

These checks verify the prototype's staged import, persistence gate, dense-prefix order assertion, and regression fixtures. They do not establish original-app output parity. Sparse creator RNG seed/state, generated-person secondary fields, saveface queue flush behavior, arbitrary in-session dictionary mutations, and event 55/58 original-app replays remain unresolved. The related matrix rows remain partial.

## Follow-up: sparse-load person-face projection

The sparse-load repair now preserves the mapped face-cache effects of `root.creatperson` and the subsequent `persons_face` table load. The generated vector remains keyed by the temporary creator ID; a valid imported face row for the repaired target ID is attached to that repaired person, and a source row for the creator ID takes precedence over the transient generated cache. Face-cache state is not falsely rebound to the target when its source row is absent. The saveface queue's eventual on-disk flush and original-app rendering remain unverified.

Current-tree focused verification after this follow-up:

- `node --test --test-reporter=dot test/native-save-import.test.mjs`: pass, 50 tests.
- `node --test --test-reporter=dot --test-name-pattern='previews a native save before replacing the browser save and then imports it' test/ui.test.mjs`: pass, 1 selected test; 123 skipped by name filter.
- `node --check src/game.mjs && node --check test/native-save-import.test.mjs`: pass.
- The 996-test full-suite result above was recorded before this follow-up and was not rerun afterward.

## Follow-up: requeue a restored face after sparse repair

The hash-pinned `root.loadgame` route at `0x00C07640` passes valid face vectors found for live people to `root.savenewface`. A sparse-repair person whose target-ID `persons_face` vector is restored now carries `nativeFaceSaveQueued`, matching that post-load route. A missing target-ID vector remains unresolved and is not marked as a valid queued face; the generated vector remains under its temporary creator ID.

Current-tree checks after this follow-up:

- `node --test --test-reporter=spec test/native-save-import.test.mjs`: pass, 50 tests.
- `node --test --test-reporter=spec --test-name-pattern='native archive projects only queued generated-person faces' test/native-archive-view.test.mjs`: pass, 1 selected test; 43 skipped by name filter.
- `node --test --test-reporter=spec --test-name-pattern='previews a native save before replacing the browser save and then imports it' test/ui.test.mjs`: pass, 1 selected test; 123 skipped by name filter. The accepted import persists the repaired person's target face and queue marker.
- `node --check src/game.mjs` and `node --check test/native-save-import.test.mjs`: pass.
- The sparse target-face assertion failed before the implementation change and passes afterward.

This records the model's enqueue state only. Native `dns.saveface` flush/merge behavior, original-app `.sa` save/reload acceptance, and original portrait rendering remain unverified. The 996-test full suite has not been run after this follow-up.
