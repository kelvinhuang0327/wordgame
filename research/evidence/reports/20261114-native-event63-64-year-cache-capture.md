# Native event 63/64 sect-history year-cache capture

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned `history.re` branches for sect events 63 and 64 build their date prefix from `root.ints["year"]` synchronously when `root.addhistorya` formats the row. The local sect-history producer stored only a calendar label, so the renderer used that label even when a distinct root-year cache value was available.

## Repair

- `appendNativeGuestIncidentHistory` now snapshots the currently held root-year cache into the sect event record for both event 63 and 64.
- The history renderer prefers that snapshot and describes the source as `root.ints['year']`; records without snapshot metadata keep the legacy calendar-label fallback.
- The save validator checks optional year-marker consistency while accepting older records that have no year fields.
- Personal `person.addhistory` time remains explicitly unknown; this repair only covers the separate sect `root.addhistorya` record.

## Evidence

- `research/evidence/native-history-text-resources-analysis.json` pins both formatter branches, their five-/seven-slot output order, and their synchronous `root.ints['year']` read.
- `research/evidence/native-guest-departure-analysis.json` pins each root payload and establishes that the target personal-history write precedes the sect-history write.
- `src/game.mjs` updates the sect record at its writer boundary; `src/native-history-display.mjs` applies the captured value.

## Verification and limits

- Focused event 63/64 producer and save-validation regression: PASS.
- Focused event 63 formatter regression: PASS, including a native-cache year that differs from the local season label.
- Focused chronicle consumer UI regression: PASS, 1/1; the five-/seven-segment entries and clickable info-name behavior remain intact.
- Source and test syntax checks plus scoped `git diff --check`: PASS.
- The original app was unavailable. The exact native cache refresh value at these writer paths, runtime display, archive save/reload, and page layout remain unverified; matrix rows 2 and 15 remain partial.
