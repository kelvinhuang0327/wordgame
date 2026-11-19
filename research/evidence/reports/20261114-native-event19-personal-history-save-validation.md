# Native event 19 personal-history save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned build 1.368 death-fly heir branch writes personal event 19 on the deceased person after storing the selected heir ID. The formatter input is `[year,19,heirPersonId]`. The current producer saves this payload and year prefix, but the validator checked only the heir ID, so inconsistent payload arrays could pass a whole-save check.

## Repair

- Event 19 now validates the exact payload, offset, year prefix, and Int32 range against `heirPersonId` and the known/unknown year marker.
- Pre-migration event-19 records with the known heir field and no payload metadata remain accepted.
- Regression coverage checks valid current and pre-migration shapes plus malformed payload, offset, year, and heir metadata at record and whole-save levels.

## Evidence

- `research/evidence/native-person-death-analysis.json` pins the event-19 heir branch and writer ordering.
- `research/evidence/native-person-history-formatter-analysis.json` pins the event-19 personal formatter fields.
- `research/evidence/reports/20261113-native-event19-20-personal-history-export.md` records the writer owner, payload shape, and archive projection.

## Verification and limits

- Regression was run before the code change and failed because malformed event-19 metadata was accepted.
- Focused event-19/20 and death-history checks: PASS.
- `test/native-archive-view.test.mjs`: PASS.
- Original-app save/reload remains unverified. Matrix rows 11 and 15 remain partial.
