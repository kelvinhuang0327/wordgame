# Native event 57 personal-history archive support

Date: 2026-11-13 (Asia/Taipei)

## Result

Added a bounded archive decoder and renderer for saved personal-history rows with event ID 57. This closes the personal-row formatter gap for the confirmed eight-field `persons_log` shape. It does not connect the separate `person.adday` writer clusters to the event-57 expiry path, and it does not resolve event-57 sect-history persistence.

## Hash-pinned formatter evidence

`scripts/analyze_native_event57_personal_history.py` verifies the installed build-4 UnityFramework and metadata, the `infohistory.re` dispatch entry, raw StringLiteral handles, writer anchors, `person.addhistory` save binding, and the existing expiry-path disassembly. Its generated report is `research/evidence/native-event57-personal-history-analysis.json` (SHA-256 `018835e0169bf8d090199486dd78b1ecff914134eea6ccd9a48f799ea6552830`).

The personal dispatcher maps event 57 to `0x00AF273C`. Its formatter input is `[year, 57, namePersonId, familyCode, infoPersonId, equipmentCategoryId, equipmentId]`. It returns seven ordered segments:

1. `event0 + year + event1`
2. `name{list[2]}`
3. `eventt570`, with `fami{list[3]} + de` inserted unless the family code is `-1`
4. `info{list[4]}`
5. `eventt571`
6. `equip{list[5]}_{list[6]}`
7. `eventt572`

The same-build TextAsset supplies `eventt570=被`, `eventt571=設計陷害，裝備法寶`, and `eventt572=因擋下致命一擊而損毀`. The updated resource inventory now includes these three candidates under event 57.

Three `person.adday` personal writers allocate seven-element arrays and call `person.addhistory` at `0x00B130D4`, `0x00B1B4AC`, and `0x00B1B568`; their receiver registers are X21, X21, and X19. The formatter shape is independent of the unresolved runtime values and trigger relationships at those writer sites. `person.addhistory` prepends the native year and serializes an ID-prefixed row, so the archive row is `[ownerPersonId, year, 57, namePersonId, familyCode, infoPersonId, equipmentCategoryId, equipmentId]`.

## Prototype change

- `src/native-archive-view.mjs` recognizes exactly five tail values for event 57 and validates the family-code and equipment-category ranges.
- `src/native-history-display.mjs` reconstructs the seven formatter segments, including the `-1` family sentinel.
- Equipment-name lookup fails closed if the item does not have a uniquely resolvable saved name.
- No event-57 record was added to the expiry handler.

## Verification and remaining gaps

- `python3 -B scripts/analyze_native_event57_personal_history.py`: PASS.
- `python3 -B scripts/analyze_native_history_text_resources.py`: PASS; 203 resource candidates across 83 event IDs.
- No product test suite was run for this increment.
- The original app was unavailable, so saved-row acceptance and visual rendering parity remain unverified.
- The separate event-57 sect-history rows, their display formatter, and the trigger/owner mapping for each personal writer remain open. The event-57 expiry handler itself still only reaches the shared `root.guestevent` tail and writes no event-57 history.

## 2026-11-13 sect-history follow-up

The sect formatter and display path are now mapped separately: both `root.addhistorya` writers use six-element arrays, and `history.re` emits six slots in the order pinned by [the sect-history analysis](../native-event57-sect-history-analysis.json). The formatter display is implemented in `src/native-history-display.mjs` and wired into the sect-history view. Writer triggers and runtime owner values remain unresolved; the writer sites are not connected to the event-57 expiry branch.

The writer receiver registers and one `_guest` gate are now pinned in the sect-history analysis. Runtime owner IDs and a unique trigger attribution remain unresolved because multiple `person.adday` paths reach the later writer cluster.
