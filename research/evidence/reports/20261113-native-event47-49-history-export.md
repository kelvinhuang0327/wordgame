# Native events 47/48/49 personal-history export

## Finding

The hash-pinned formatter evidence for build 1.368 identifies the personal input as `[year, eventId, relationCode, deceasedSourcePersonId]`. The native `person.reladead` writer stores the event ID at payload index 1, relation code at index 2, and deceased source ID at index 3, then calls `person.addhistory` on the related living person. The previous local personal input inserted the recipient ID at index 2, shifting the two native fields and producing a five-value payload.

## Changes

- `src/game.mjs` now records personal inputs as `[year, eventId, relationCode, sourcePersonId]`; save validation rejects the former duplicate-recipient shape while retaining the owner relationship as separate metadata.
- The current-save migration rewrites only that exact prior five-value shape when person owner, year, event, relation code, and source ID all agree; inconsistent values remain rejected, and migration does not mutate its input object.
- `src/native-archive-view.mjs` now projects sequenced events 47/48/49 to `persons_log` as `[personId, year, eventId, relationCode, sourcePersonId]`. Projection fails closed for mismatched owner IDs, unsupported relation codes, invalid source IDs, unknown years, missing sequence values, duplicate sequence values, and unknown archive encodings.
- Focused tests cover the personal payload, exact legacy-save migration and rejection of inconsistent legacy values, all three events in writer order, decode and personal-rendering semantics, and native-directory codec round trip.

## Verification

- `node --test --test-name-pattern='person.dead mirrors reladead|current saves migrate only the exact legacy event-47/48/49|native archive exports death-related personal events' test/game.test.mjs test/native-archive-view.test.mjs` — 3 passed, 559 unrelated tests filtered.
- `node --test test/native-archive-view.test.mjs` — 71/71 passed, including the archive UI adapters and all mapped-history projections.
- `node --check` passed for both edited source files and both focused test files.
- `git diff --check` passed.
- `python3 -B scripts/analyze_native_person_death.py` — PASS.
- `scripts/analyze_native_history_text_resources.py` could not complete: its expected source hash for the already-modified `research/evidence/native-legacy-creation-analysis.json` does not match the current working tree. This is a broader inventory check, not one of the focused event tests.

## Remaining acceptance gap

The local implementation matches the pinned static input shape and passes its focused checks. A controlled write, save/reload, and rendered-history comparison in the original build 1.368 app has not been performed because that runtime is unavailable. Matrix rows 11, 13, and 15 now record this local coverage and remain `PARTIAL_MODELED`; this does not close those rows or establish overall 27-row completion.
