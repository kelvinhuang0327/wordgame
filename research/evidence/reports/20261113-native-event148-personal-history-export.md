# Native event 148 personal history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned event-148 writer analysis records the personal payload `[148, source.id, candidate.id]` on both people. It calls `person.addhistory` on the source at `0x00B1F548`, then on the candidate at `0x00B1F59C`; `person.addhistory` prefixes the captured root year. The local decoder, history display, and save validator already understood this format, but the native archive projector omitted new event-148 rows.

## Repair

- Event-148 personal records receive a shared history-order token in source-then-candidate writer order.
- Archive projection appends each owner's row only when its ID is one of the two distinct payload IDs, the year-prefixed payload matches, the archive encoding is confirmed, and the sequence is unique.
- Existing imported rows remain in place; missing sequence values and owner/payload mismatches fail closed.

## Evidence

- `research/evidence/native-sect-history-event148-analysis.json` pins the two personal writer receivers/call order, source/candidate payload, native formatter dispatch, and resources.
- `src/native-archive-view.mjs` already decodes event-148 personal rows and `src/native-history-display.mjs` renders the confirmed five segments.

## Verification and limits

- Focused event-148 archive projection test: PASS, 1/1. Covers both owners in writer order, owner mismatch and missing-sequence rejection, native import validation, display, codec round-trip, and source archive immutability.
- Focused event-148 save-shape and personal/sect renderer tests: PASS, 2/2.
- JavaScript syntax checks and `git diff --check`: PASS.
- Full suite and controlled build 1.368/4 replay were not run. Event-148 trigger/RNG parity, original-app `.sa` acceptance, and rendered layout remain unresolved; matrix rows 13 and 15 remain partial.
