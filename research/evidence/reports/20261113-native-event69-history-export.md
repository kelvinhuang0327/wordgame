# Native event 69 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The build 1.368 event-69 analysis pins the personal writer input `[0, 69]`; `person.addhistory` replaces index 0 with `root.ints['year']` before storing it. Its formatter produces the year prefix, year value, year unit, and `eventt690`. The local producer captured the overwritten `[year, 69]` record and the personal renderer understood it, but the save archive adapter did not decode or export event 69.

## Repair

- Event-69 personal history now receives a unique local order token.
- Archive decoding accepts event-69 rows with no tail, reconstructing `[nativeYear, 69]`.
- Archive projection emits `[personId, nativeYear, 69]` only when the captured Int32 year, exact payload, and unique sequence validate. Unknown years, malformed input, and missing sequence remain skipped.
- The existing event-69 personal formatter and save validator are reused. The sect feed remains a separate persistence boundary.

## Evidence

- `research/evidence/native-event69-leave-history-analysis.json` SHA-256: `b17ca0ea17b6aec6ab42d1d9826291d19005329a877f47d794dede64b84e4f3c`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` SHA-256: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.

## Verification and limits

- Focused event-69 producer, archive projection/codec, and formatter checks: PASS, 5/5 (195 unrelated tests skipped).
- Combined event-69 and event-110/111 focused regression: PASS, 8/8 (212 unrelated tests skipped).
- Projection regressions verify writer order, reconstructed year input, formatter output, malformed input, unknown year, missing sequence, and native save codec round-trip.
- The complete suite and controlled build 1.368 replay were not run. Native archive acceptance, rendered output, equipment-dependent effects, and Unity RNG parity remain unverified; matrix row 20 stays `PARTIAL_MODELED`.
