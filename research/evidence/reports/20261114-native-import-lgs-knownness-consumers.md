# Native import `lgs` knownness consumers

## Finding

The pinned `person` layout declares `lgs` as `Boolean[8]` at `+0x88` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`). The importer preserves the raw record and marks `nativeLinggenDataKnown=false` when the list is absent, malformed, or has the wrong length. It also keeps a safe Boolean projection for local display. Several downstream calculations validated only that projected array, so a malformed source entry was treated as a real `false` value.

The regression reproduced the defect: imported `lgs = [false, true, 1, true, ...]` was projected as `[false, true, false, true, ...]`, and the equipment scaling helper returned factor `1` despite the source marker saying the lgs data was unknown.

## Repair

`src/game.mjs` now uses the lgs knownness marker in equipment scaling, c1 condition matching, book and legacy effect refresh, book and legacy generation, and `person.cday` `_lg_work` projection. The event-142 legacy-generation caller passes the marker through. A save with a non-Boolean `nativeLinggenDataKnown` value is rejected. Unconstrained c1 conditions can still resolve true because they do not inspect lgs; scaling that needs the active-flag denominator remains unknown.

The native imported record is preserved unchanged. Valid `lgs` vectors without an explicit local knownness marker remain supported for generated and older prototype records.

## Verification

- The new regression failed before the repair with actual equipment factor `1` instead of `null`.
- Focused importer, equipment, book, legacy, and work selection passes 23/23 (582 unrelated tests filtered out).
- The full focused importer file passes: `node --test --test-reporter=spec test/native-save-import.test.mjs` — 89/89.
- `node --check src/game.mjs`, `node --check test/native-save-import.test.mjs`, and scoped `git diff --check` pass.
- This is a local-data fail-closed correction. Original-app import/reload and runtime comparison remain unavailable.
