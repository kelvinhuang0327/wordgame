# Native persons_log year adaptation for personal history

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica matrix row 15: rendering imported `persons_log` personal history rows
with the year retained in the native row.

## Evidence

- The confirmed `persons_log` row layout is `[personId, year, eventCode, ...tail]`.
- `research/evidence/native-person-history-year-analysis.json` confirms that
  `person.addhistory` replaces the input year with `root.ints["year"]` and that
  `persons_log` stores that value in its separate year field.
- Hash-pinned formatter evidence covers events 2, 7, 17/18, and 19/20; mapped
  formatters also cover events 78–80 and 139.

## Change

`nativeArchivePersonalHistoryRecord()` now carries the saved year into
`nativeYearKnown` and `nativeYear` for supported date-bearing personal history
events 2, 7, 17–20, 78–80, and 139. The related formatters report the actual
year source; event 37's existing native-year path now reports that source
accurately as well. Imported archive history uses the saved row year instead
of falling back to the prototype season label. Source rows remain unchanged.

## Verification

- `node --test test/native-archive-view.test.mjs` — 62 passed.
- `node --test test/native-history-display.test.mjs` — 88 passed.
- Focused formatter selection for events 2, 7, 17–20, 37, 78–80, and 139 — 9 passed, 79 filtered.
- `node --check src/native-archive-view.mjs`, `src/native-history-display.mjs`, and `test/native-archive-view.test.mjs` — passed.

## Limits

This fixes the year source when displaying the listed persisted archive rows.
Other event variants, live callsite year-cache ordering, native line wrapping,
original-app rendering, and `.sa` load/save acceptance remain unverified. Replica
matrix row 15 remains `PARTIAL_MODELED`.
