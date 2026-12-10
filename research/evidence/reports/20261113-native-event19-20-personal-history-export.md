# Native personal history export for events 19 and 20

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned `person.deadfly` Ghidra pseudocode confirms that event 19 is the heir branch and event 20 is the no-heir branch. Both call personal-history writer `0x00B452A4` with the deceased person as receiver. Event 19 stores the selected heir ID before the personal write; its personal row therefore carries the heir ID. The event 20 branch adds no heir tail field. In both branches the personal write precedes the corresponding sect-history write. These personal writes occur before the later legacy-inheritance personal history writes in the procedure.

The native personal-history layout is year-prefixed, so the local input payloads are `[year, 19, heirPersonId]` and `[year, 20]`. This identifies the writer owner and row payload shape from local disassembly evidence; it does not establish behavior against the shipped app at runtime.

## Repair

- Local death-fly history records now retain the deceased person as owner, captured native year, exact event payload, and shared personal-history sequence.
- Archive projection accepts event 19 only with a distinct, valid heir ID matching the record metadata; event 20 accepts only its single event-ID payload and no heir metadata.
- The static analyzer now pins both personal writer calls, event 19's heir-store-before-write order, event 20's missing heir tail, personal-before-sect order, and the personal writes' placement before legacy-inheritance history writes.

## Evidence

- `research/evidence/native-person-deadfly-ghidra-evidence.json` contains the hash-pinned Ghidra procedure used for the writer and field-order trace.
- `research/evidence/native-person-death-analysis.json` records the analyzer result and the event 19/20 personal writer mappings.
- `research/evidence/native-person-history-year-analysis.json` establishes the year-prefixed personal-history row layout.
- `scripts/analyze_native_person_death.py` checks the event markers, heir store, personal writer, sect writer, and subsequent legacy personal writers.
- `src/game.mjs` captures the local event owner/year/payload/sequence; `src/native-archive-view.mjs` validates and projects the rows.

## Verification and limits

- Static native-evidence analyzer: PASS.
- JavaScript syntax checks, Python AST parse, and `git diff --check`: PASS.
- Focused regression `native archive exports death-fly events 19/20 to the deceased owner in sequence order`: PASS. It checks owner and payload rows, sequence ordering, local rendering, and save-directory codec round-trip.
- Controlled build 1.368 `.sa` acceptance, original-app rendering comparison, and complete death-trigger/RNG parity remain unverified.
