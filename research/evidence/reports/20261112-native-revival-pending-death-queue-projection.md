# Native death queue save projection boundaries

Date: 2026-11-12 (Asia/Taipei)

## Finding

The save projection previously treated every ID in `nativeDeadPersonIds` as absent from the live roster, even if the current local person had already been revived. It consequently removed a revived person from `livepersons_n_value` while also appending that person to `deadpersons_n_value`.

The hash-pinned `person.set_live(true)` path writes `_live=true` and returns before reading or changing `dns.deadperson`. The pinned `root.qsavegame` dead-person writer separately copies that queue, filters IDs only by whether `dns.persons` contains them, serializes each matching person, appends the rows, and clears the queue after writing. Thus a death followed by revival before the save can leave the ID queued while its current person is alive. The source analysis does not establish every detail of the live-person table writer, so retaining an existing live source row in this case is an evidence-based projection inference, not a runtime-confirmed writer rule.

The same queue is also not proof that `person.deadfly` ran. `person.set_live(false)` appends the ID; `person.dead` calls that setter, then returns early for guests before calling `deadfly`. Other mapped callsites also use `set_live(false)` without `person.dead`. The dead-person writer serializes the current person object, so it preserves whatever equipment state the person has when the queue is flushed. The projection had instead forced every queued row's five equipment slots to `-1`, which incorrectly applied the deadfly effect to set-live-only paths.

## Repair

`projectNativeDeadPersonArchive` now projects an existing live row whenever the current person is alive, even if that ID is also queued for a death snapshot. It appends the pending snapshot independently and removes a queued ID from the live table only when the current person is not alive. If no native live source row exists, this change does not synthesize a full row.

For each queued snapshot, the projector now uses known current equipment slots. The mapped `person.deadfly` model clears those local slots, so a confirmed full-death path still emits five `-1` values. A set-live-only path keeps its known occupied slots and item owner. Missing slot provenance remains unchanged and is reported as skipped.

The existing archive rows remain immutable. A separate ZIP-export repair now verifies local queue consumption only after successful export and persistence, and verifies duplicate-free re-export. Native `qsavegame` repeated-cycle behavior and original-app reload acceptance remain open.

## Evidence and verification

- `research/evidence/native-person-death-analysis.json` pins that `person.set_live(true)` stores `_live` and returns before the dead-person-list operation; its `qsavegame_reader` section pins queue deduplication, `dns.persons` membership filtering, person serialization, append, and clear.
- The same analysis records `person.dead`'s guest early return before `person.deadfly` and the five equipment-slot clears performed by `deadfly`. Queue membership alone therefore cannot select the deadfly projection.
- `research/evidence/native-dead-snapshot-delta-analysis.json` supports removal of newly archived deceased IDs from the live roster for one captured snapshot pair. It does not cover revive-before-save behavior.
- Regression: `a revived person still queued for death keeps its live row and pending death snapshot`.
- Regression: `a queued set-live transition preserves equipment when deadfly did not clear the local slots`; the ordinary full-death regression still verifies empty slots and owner transfer when local deadfly state is known.
- `node --test --test-reporter=spec test/native-archive-view.test.mjs test/native-archive-ui.test.mjs`: PASS, 78/78.
- `node --check src/native-archive-view.mjs`, `node --check test/native-archive-view.test.mjs`, and `git diff --check`: PASS.

The original 1.368 build-4 app was unavailable for a controlled revive/save/reload comparison. The live-table writer and repeated queue-flush behavior also remain open. Row 6 remains partial.
