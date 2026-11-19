# Native legacy-inheritance history save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned build 1.368 writer and formatter evidence fixes the personal payloads as event 17 `[year,17,heirId,legacyId]`, event 7 `[year,7,sourceId,legacyId]`, and event 18 `[year,18,legacyId]`. The save validator checked only the role IDs and legacy ID, so contradictory payload arrays and year prefixes could pass whole-save validation.

## Repair

- Events 7, 17, and 18 now validate payload offset, exact event/ID order, signed Int32 bounds, captured year marker, and matching year-prefixed native input.
- Payload-free pre-migration records remain accepted when their existing source/heir/legacy fields are valid.
- Regression cases cover direct and whole-save acceptance/rejection for all three event forms.

## Evidence

- `research/evidence/native-person-death-analysis.json` pins the deadfly inheritance writer branches and call order.
- `research/evidence/native-person-history-formatter-analysis.json` pins event 7/17/18 formatter inputs.
- `research/evidence/reports/20261113-native-legacy-inheritance-history-export.md` records the payload shapes and archive projection behavior.

## Verification and limits

- Regression was run before the code change and failed because malformed event-7 metadata was accepted.
- Focused event-7/17/18, event-2/20, and death-history checks: PASS.
- `test/native-archive-view.test.mjs`: PASS.
- Controlled build 1.368 import/reload remains unverified. Matrix rows 11 and 15 remain partial.
