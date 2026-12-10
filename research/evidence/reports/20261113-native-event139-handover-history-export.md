# Native event 139 handover-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

Hash-pinned `root.dischoosejob1` evidence shows a personal event-139 call to `person.addhistory` at `0x00BA2028`. The caller's pre-mutation input is `[0, 139]`; the shared `person.addhistory` writer replaces the first payload value with `root.ints['year']`, so the saved `persons_log` row is `[person.id, year, 139]`. The event-139 formatter emits one date-prefixed segment using `eventt1390`.

## Repair

- Sect-master handover now captures the available native year and assigns a shared personal-history sequence while keeping the verified pre-mutation marker `[0, 139]`.
- The archive projector writes `[person.id, nativeYear, 139]` only when the known native year, marker payload, sequence, and appendable archive format validate.
- Existing event-139 decode and display behavior is retained; unknown year or sequence fails closed.

## Evidence

- `research/evidence/native-person-history-formatter-analysis.json` records the call site, pre-mutation payload, formatter input, resource key, and output segment.
- `research/evidence/native-person-history-year-analysis.json` pins the year mutation and `persons_log` row construction.
- Source hashes for the same-build `root.txt`, `person.txt`, `infohistory.txt`, and the referenced handover/year analyses match their pins.

## Verification and limits

- `test/native-archive-view.test.mjs`: PASS, 80/80. The new case checks sequence ordering, unknown-year/sequence and malformed-marker rejection, decode/display, codec round-trip, and source immutability.
- Focused handover producer regression: PASS, 1/1. Lifespan-pill producer regressions: PASS, 3/3. Event-65 regression: PASS, 14/14.
- Syntax checks and `git diff --check`: PASS.
- The handover-time refresh point for `root.ints['year']` and controlled build 1.368 output remain unverified. This repair keeps rows partial in matrix rows 14 and 15.
