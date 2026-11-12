# Native personal-history event 93 archive rendering

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica matrix item 15, Save compatibility: preserve and render the native year
for a personal longevity-pill event in imported `persons_log` rows.

## Evidence

- `native-lifespan-pill-analysis.json` identifies the personal writer as
  `root.useitem2 -> person.addhistory` for event 93.
- `native-person-history-year-analysis.json` confirms that `person.addhistory`
  captures `root.ints["year"]` and that `persons_log` rows store
  `[personId, year, eventCode, ...tail]`.
- `native-event93-personal-history-analysis.json` pins the event-93
  `infohistory.re` branch and its single output entry:
  `event0 + list[0].ToString() + event1 + eventt930`.
- The event-specific `eventt930` key is selected from the same-build resource
  candidate by the pinned branch lookup slot. That key-to-resource association
  is not independently confirmed by a live localization lookup trace.

## Change

The archive adapter maps `[personId, year, 93]` to formatter input
`[year, 93]`. The personal-history renderer now displays the captured year and
event text as one native output entry. New event-93 records persist the mapped
payload `[93]`, offset, and `[year, 93]` formatter input. Save validation checks
that mapped shape while continuing to accept older event-93 records that have
no explicit payload metadata. The in-memory archive row is not modified.

## Verification

- Longevity-pill, event-147 compatibility, and personal/sect save tests:
  3 passed, 440 filtered.
- `node --test test/native-archive-view.test.mjs`: 63 passed.
- `node --test test/native-history-display.test.mjs`: 88 passed.
- `npm run analyze:native-event93-personal-history`: PASS; dispatch target,
  saved writer input, and one-entry formatter output match the pinned evidence.

## Remaining limits

Original-app personal-history line wrapping and controlled rendering remain
unobserved. The `eventt930` resource identity remains derived from the
same-build event-specific candidate. The broader Save compatibility matrix
item remains `PARTIAL_MODELED`; this change does not establish generated `.sa`
acceptance or full original-app save/reload parity.
