# Native event 93 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned event-93 analysis identifies the personal `persons_log` row as `[person.id, root.ints['year'], 93]`, with formatter input `[root.ints['year'], 93]`. The archive decoder and renderer already recognized event 93, but newly created local event-93 records were not included in the `persons_log` projection.

## Repair

- Lifespan-pill use and sect-master revival now append their personal event 93 through the shared direct-history writer.
- Event 93 receives a shared `nativeHistorySequence`, preserving its order relative to other supported personal-history writes.
- The archive projector emits `[person.id, nativeYear, 93]` only for the confirmed `[year, 93]` payload shape, a known Int32 year, a valid sequence, and a confirmed appendable archive format. It skips missing-sequence and malformed payloads.
- Imported archive rows remain retained in place and are not appended again.

## Evidence

- `research/evidence/native-event93-personal-history-analysis.json` pins the writer row shape and formatter input; all recorded source hashes match the local evidence sources.
- The existing event-93 decoder, save validator, and renderer handle the projected row format.

## Verification and limits

- `test/native-archive-view.test.mjs`: PASS, 78/78. The new projection test checks sequence ordering, malformed/missing-sequence rejection, save validation, display adaptation, codec round-trip, and source immutability.
- Focused event-93 pill-use and sect-master revival tests: PASS, 2/2.
- Event-65 regression: PASS, 14/14. Syntax checks and `git diff --check`: PASS.
- The full suite and controlled build 1.368 comparison were not run. Native file acceptance, original-app rendering, the separate native personal-history time field, and end-to-end pill behavior remain unresolved; matrix rows 6 and 15 stay partial.
