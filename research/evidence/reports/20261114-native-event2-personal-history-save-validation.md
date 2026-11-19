# Native event 2 personal-history save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed build 1.368 evidence maps the type-1 `root.checkprot` death path to personal event 2 before `person.deadfly`, and the personal formatter consumes `[year, 2]`. The local producer already captures this input and its writer sequence, but `isValidNativePersonHistoryRecord` returned `true` for every event-2 record, including malformed payload metadata.

## Repair

- Event 2 now uses the shared single-event validator. When payload metadata is present, it requires offset 1, personal payload `[2]`, and a signed Int32 input `[knownYear-or-0, 2]` consistent with the year-known marker.
- Payload-free legacy marker records remain valid.
- The save regression checks direct record validation and whole-save rejection for malformed payload, offset, year input, and year capture.

## Evidence

- `research/evidence/native-person-death-analysis.json` records event-2 death history before `person.deadfly` side effects.
- `research/evidence/native-person-history-formatter-analysis.json` pins the formatter input shape `[year, 2]`.
- `research/evidence/reports/20261113-native-legacy-inheritance-history-export.md` summarizes the native writer and its year prefix.

## Verification and limits

- Regression was run before the code change and failed because malformed event-2 metadata was accepted.
- Focused event-2/event-97/event-102 save tests and death-history regressions: PASS.
- `test/native-archive-view.test.mjs`: PASS.
- No native app was available for a controlled save/reload check. Matrix rows 11 and 15 remain partial.
