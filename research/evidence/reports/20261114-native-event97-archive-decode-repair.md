# Native event 97 archive decoder repair

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned build 1.368 evidence records personal event 97 as `[year, 97]`; the `persons_log` row is `[personId, year, 97]` with no tail. The archive projector already emitted that row only when the event payload, captured year, and unique local writer sequence were valid. The archive decoder listed event 97 as a zero-tail format but had no event-97 decode branch, so a projected row lost its year and native input payload when read back.

## Repair

- `nativeArchivePersonalHistoryRecord` now decodes event 97 with its saved Int32 year and reconstructs payload `[97]`, `payloadOffset: 1`, and `nativeInputPayload: [year, 97]`.
- The game-save validator now checks canonical event-97 payload/year metadata and preserves legacy marker-only records that have no payload fields.
- A focused archive regression checks writer-sequence ordering, rejection of missing sequence/unknown year/malformed payload/duplicate sequence, personal formatter rendering, native `.sa` codec round-trip, and source-archive immutability.

## Evidence

- `research/evidence/native-person-death-analysis.json` pins the tag-12 personal event-97 writer and its `[97]` payload.
- `research/evidence/native-person-history-year-analysis.json` pins the year-prefixed `persons_log` row format.
- `research/evidence/native-person-history-formatter-analysis.json` and `research/evidence/native-history-text-resources-analysis.json` pin the event-97 formatter branch and localized resource.
- The corresponding decoder and regression are in `src/native-archive-view.mjs` and `test/native-archive-view.test.mjs`.

## Verification and limits

- Focused event-97 archive projection/decoder/display/codec regression: PASS, 1 selected test; 96 tests skipped by name filter.
- `test/native-archive-view.test.mjs`: PASS, 97/97; `test/native-archive-ui.test.mjs`: PASS, 11/11.
- `node --check` passed for `src/game.mjs`, `src/native-archive-view.mjs`, and `test/native-archive-view.test.mjs`.
- `git diff --check` passed for the changed source and test files.
- The full suite and controlled build 1.368 replay were not run. Native `.sa` import/reload acceptance, event-time year-cache timing, sect-history archive persistence, and original-app rendered comparison remain unverified.
- 2026-11-14 follow-up: tag-12 validation and producer regressions for events 97/102 pass 4 selected tests; current archive view and archive UI suites pass 98/98 and 11/11. Both canonical records are validated strictly, while payload-free legacy markers remain accepted. Full suite and native-App replay remain unverified.
