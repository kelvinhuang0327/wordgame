# Native event 65 personal history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned 1.368/4 event-65 handler writes a personal row to the rescued candidate before the sect history and shared guest-event call. The personal input is `[year, 65, source.fami, source.id]`; `source.fami == -1` selects the formatter's name-token branch. The formatter and personal-history decoder/display already recognized event 65, but the save projection did not append new event-65 rows, and the decoder's confirmed tail-length table did not include the event.

## Repair

- Assign event 65 a shared `nativeHistorySequence` when its personal row is produced.
- Export only sequence-bearing, year-known event-65 records whose family code and rescued-by ID match the confirmed schema and whose owner differs from the source person.
- Decode the two-value archive tail as family code plus rescued-by person ID; reject self-reference and unknown family codes while preserving the `-1` name-token route.
- Keep imported `persons_log` rows in place and do not infer ordering for local event-65 records with missing or duplicate sequence values.

## Evidence

- `research/evidence/native-guest-event65-expiry-analysis.json` pins the writer's candidate owner, exact personal and sect payloads, personal-before-sect call order, and the `fami == -1` formatter branch.
- `research/evidence/native-history-text-resources-analysis.json` maps the personal `eventt650` and `eventt651` formatter resources.

## Verification and limits

- `node --test test/native-archive-view.test.mjs`: PASS, 76/76. Covers export order, both family branches, wrong-owner and missing-sequence rejection, display, codec round-trip, and source archive immutability.
- `node --test test/native-event65-expiry.test.mjs`: PASS, 14/14. Producer regression confirms event 65 receives the shared history sequence.
- `node --check src/game.mjs`, `node --check src/native-archive-view.mjs`, `node --check test/native-archive-view.test.mjs`, and `git diff --check`: PASS.
- Full suite and controlled build 1.368/4 replay were not run. Unity RNG parity, unsupported candidate-roster mutations, native missing-localization behavior, rendered wrapping, and overall application equivalence remain unresolved.
