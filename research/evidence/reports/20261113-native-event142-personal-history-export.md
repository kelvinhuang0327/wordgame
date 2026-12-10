# Native event 142 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

In the pinned `person.adday` instruction stream, event 142 (`0x8E`) writes a five-field payload: event ID, source ID, recipient ID, equipment category, and native equipment ID. The source owner's `person.addhistory` call is at `0x00B21890`; the recipient's follows at `0x00B21904`. The fields are loaded from X19 (source), X20 (recipient), and X21 (equipment). The shared `person.addhistory` writer prefixes the current root year in the saved `persons_log` row.

## Repair

- Event-142 personal history now receives shared sequence values in source-then-recipient order.
- The archive projector exports each owner's row only when the owner is one of the two distinct payload IDs, all equipment fields match the payload, the year and sequence are valid, and the archive format is appendable.
- Existing event-142 decoding, save validation, and six-segment personal rendering are reused.

## Evidence

- `person.txt` is hash-pinned in the local event-83/person-adday evidence; its event-142 stores and callsites were checked directly.
- `research/evidence/native-event83-personal-history-analysis.json` maps X19/X20 to source/candidate in the same `person.adday` method.
- `research/evidence/native-person-history-year-analysis.json` pins the shared year-prefix and `persons_log` row schema.
- The event-142 archive decoder and renderer are already covered by `test/native-archive-view.test.mjs` and `test/native-history-display.test.mjs`.

## Verification and limits

- `test/native-archive-view.test.mjs`: PASS, 81/81. The new projection case checks source-then-recipient order, wrong-owner and missing-sequence rejection, decode/save validation, rendering, codec round-trip, and source immutability.
- Focused event-142 producer and formatter regressions: PASS, 1/1 each. Syntax checks and `git diff --check`: PASS.
- The full suite and controlled build 1.368 comparison were not run. Event trigger/RNG parity, original-app archive acceptance, and rendered layout remain unresolved; matrix rows 7, 13, and 15 stay partial.
