# Native event 91/92 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned `person.adday()` path writes the same personal event payload `[eventId, sourceId, tagId, partnerId]` to the source and partner. The call order is source `person.addhistory`, sect `root.addhistorya`, then partner `person.addhistory`. The shared personal writer prefixes `root.ints['year']`, so the saved `persons_log` row is `[ownerId, year, eventId, sourceId, tagId, partnerId]`.

The prototype already modeled and rendered these personal events, and native import decoded them, but the new-row archive projection omitted event 91/92 and local producer records had no order token.

## Repair

- The source and partner personal records now receive unique history sequence values in native writer order. The intervening sect article does not receive a personal-row sequence.
- The archive projector appends event 91/92 only for the exact payload, matching source/partner/tag metadata, a known Int32 year, a unique sequence, and an appendable archive encoding.
- Imported records remain in place; local rows append in source-then-partner order.

## Evidence

- `research/evidence/native-adday-partner-history-formatter-analysis.json` pins both personal formatter dispatches, payload layout, and five output segments.
- `research/evidence/native-person-adday-second-lvup-analysis.json` pins the native source/sect/partner writer order and `[year, eventId, sourceId, tagId, partnerId]` personal input.
- `research/evidence/native-person-history-year-analysis.json` binds `person.addhistory` to the year-prefixed `persons_log` row schema.

## Verification and limits

- Focused event 91/92 producer regressions: PASS, 2/2.
- Focused archive projection and native-directory codec round-trip regression: PASS, 1/1.
- Hash-pinned formatter analyzer, JavaScript syntax checks, and `git diff --check`: PASS.
- The full suite and controlled build 1.368 save/reload were not run. Native `.sa` acceptance, original-app rendering, and full trigger/RNG parity remain unverified; matrix row 15 stays partial.
