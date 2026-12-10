# Native event 20 personal-history save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned build 1.368 `person.deadfly` branch writes no-heir personal event 20 through `person.addhistory`; its formatter input is `[year, 20]`. The save validator checked only the year capture, so records with malformed event-20 payload metadata could still be persisted.

## Repair

- Event 20 now uses the shared single-event validator. Payload-bearing records require offset 1, payload `[20]`, and signed Int32 input `[knownYear-or-0, 20]` consistent with the year marker.
- Payload-free legacy marker records remain valid.
- The regression covers malformed payload, offset, input year, and year-known state at record and whole-save levels.

## Evidence

- `research/evidence/native-person-death-analysis.json` maps the no-heir event-20 branch and its writer order.
- `research/evidence/native-person-history-formatter-analysis.json` pins the event-20 formatter input shape.
- `research/evidence/reports/20261113-native-event19-20-personal-history-export.md` summarizes the writer and archive path.

## Verification and limits

- Regression was run before the code change and failed because malformed event-20 metadata was accepted.
- Focused event-2/event-20/event-97/event-102 and death-history checks: PASS.
- `test/native-archive-view.test.mjs`: PASS.
- Controlled build 1.368 save/reload remains unavailable. Matrix rows 11 and 15 remain partial.
