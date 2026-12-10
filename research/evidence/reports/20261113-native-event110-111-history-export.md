# Native event 110/111 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The build 1.368 evidence pins the event-110 and event-111 personal writer inputs as `[year, 110, personId]` and `[year, 111, petId, personId]`. The local producer already captured those inputs and the archive decoder already recognized both row tails, but the save archive projector did not whitelist these event IDs. It therefore omitted the new personal events from `persons_log`.

## Repair

- New event-110/111 personal records receive a unique local history sequence.
- The event-111 producer stops before writing personal or sect history when a known pet ID is below the accepted `-1` sentinel or outside Int32 range.
- The archive projector now exports event 110 as `[personId, year, 110, personId]` and event 111 as `[personId, year, 111, petId, personId]` only when the captured year, int32 fields, owner identity, payload shape, and unique sequence validate.
- Event 111 accepts the native `petId = -1` sentinel and rejects values below it. Owner mismatches, unknown years, missing order tokens, and malformed payloads remain skipped.
- Existing personal-history decoding and display paths are reused. The sect history feed remains a separate transient save boundary.

## Evidence

- `research/evidence/native-event110-111-history-analysis.json` SHA-256: `3ef37a836be6c8f8d6fa46e4c3559e6acab31588ee47ad093b1641101eaa53df`.
- `research/evidence/native-event110-111-formatter-resource-resolution.json` SHA-256: `fe23b71a31043f8d33ea5dd2ef61cd17743f014ea4c87669994411b06d4bf95d`.
- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` SHA-256: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- `src/native-archive-view.mjs` already had strict decoders for event 110 owner and event 111 owner/pet tail fields; this change connects those decoded layouts to newly emitted archive rows.

## Verification and limits

- Focused archive projection, event-110/111 scheduler, and personal formatter regressions: PASS, 3/3 (190 unrelated tests skipped).
- Combined event-69 and event-110/111 focused regression: PASS, 8/8 (212 unrelated tests skipped).
- The projection regression checks archive ordering, owner mismatch, the event-111 `-1` sentinel, invalid pet values, missing sequence, unknown year, and native save codec round-trip. The scheduler regression confirms a known pet ID of `-2` writes neither personal nor sect history.
- The complete test suite and controlled build 1.368 replay were not run. Native save/reload acceptance, exact rendered history comparison, event-113 upstream RNG parity, and year-cache timing remain unverified; matrix row 26 stays `PARTIAL_MODELED`.
