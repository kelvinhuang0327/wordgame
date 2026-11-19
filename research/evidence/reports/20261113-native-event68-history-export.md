# Event 68 relationship history in native archive exports

Date: 2026-11-13 (Asia/Taipei)

## Finding

The mapped leavec relationship paths write personal event 68 with input `[year, 68, relationCode, sourcePersonId]`. The existing native history adapter recognizes the two tail values, and the local relationship writer captures the year and a unique history-order token. The archive projection handled the same relationship-departure shape for event 125 but did not include event 68.

## Repair

Event 68 now uses the shared, fail-closed relationship-departure projection. It appends `[relativePersonId, year, 68, relationCode, sourcePersonId]` only when the supported relation code, source ID, year-prefixed payload, row encoding, table format, and unique order token are valid. Invalid or unsupported records are left unprojected. Imported archive rows remain untouched.

## Verification

- The focused event-68 archive regression passes, including invalid relation-code rejection, decoded tail values, and native `.sa` codec round-trip.
- `test/native-archive-view.test.mjs`: 70/70 pass.
- `test/native-event67-expiry.test.mjs`: 8/8 pass.
- Four event-64 relationship regressions pass.
- `scripts/analyze_native_event67_sect_history.py` passes; shared history writer/formatter evidence is hash-pinned in the existing analyses.

## Limits

Rows 11 and 15 remain partial. This is a source-backed local archive projection; original-app `.sa` acceptance, exact persisted ordering among unsupported history types, and controlled reload behavior remain unverified.
