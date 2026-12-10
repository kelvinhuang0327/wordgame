# Partner-child personal-history save validation repair

## Scope

This repair covers the local save validator and archive projection for the hash-pinned `person.adday` partner-child history writer. It does not claim complete person creation or original-app behavior equivalence.

## Evidence

`research/evidence/native-adday-partner-child-analysis.json` is marked `PARTIAL_HASH_PINNED_ADDAY_PARTNER_CHILD_ROUTE` and pins the app's UnityFramework SHA-256 to `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`. Its formatter evidence records personal event 87 as `[year, 87]`, personal event 88 as `[year, 88, partnerPersonId, childPersonId]`, and the sect event 88 payload as `[88, sourcePersonId, partnerPersonId, childPersonId]`. The evidence JSON SHA-256 is `e33f13bcd49deccffbd83161a008da9b5778d26c6727619beca1c3e41e87a219`.

The local writer in `src/game.mjs` emits, in order, child event 87, source event 88, and partner event 88. Before the repair, the person-history validator accepted only the linked long event-87 form and had no event-88 path. A regression assertion was added to the partner-child unit test for the three writer records; its pre-fix run failed as expected.

## Changes

- `isValidNativePersonHistoryRecord` now accepts the compact event-87 payload when its history owner and year-prefixed native input are valid, while retaining the existing linked event-87 and event-71 validator unchanged.
- The same validator now accepts personal event-88 rows with distinct owner, other-parent, and child IDs. When writer role metadata is present, it must agree with the encoded counterpart and child.
- The partner-child writer attaches the history owner ID to each local personal record, without changing write order or payloads.
- `nativeArchivePersonalHistoryRecord` now decodes compact event 87 and event 88 rows. Event 87 retains the archive owner as child; event 88 retains the row owner and counterpart as the two parents without inventing source/partner direction.
- Archive projection rejects event-87/88 rows when optional history-owner metadata conflicts with the attached owner. Event-88 projection also rejects repeated parent or child IDs.
- The matrix remains at 27 data rows and row 4 remains `PARTIAL_MODELED`.

## Verification and limits

`node --check` passed for `src/game.mjs`, `src/native-archive-view.mjs`, and `test/native-adday-partner-child.test.mjs`; `git diff --check` passed. The focused regression failed before the implementation change as expected. After the change, four focused files covering partner-child creation, native archive projection/codec, history display, and existing event-71 compatibility passed 209/209. This verifies the local regression scope, not controlled native-app behavior or complete person creation. The user reports that build 1.368 is unavailable, so native write/reload comparison and full app equivalence remain open.
