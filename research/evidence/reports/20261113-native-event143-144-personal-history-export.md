# Native event 143/144 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The fixed build 1.368 `person.adday()` stream writes replacement-spouse personal rows with payload `[eventId, candidateId, sourceId]`. For both events 143 and 144, it calls `person.addhistory` on source register X19 before candidate register X20. The shared writer prefixes `root.ints['year']`; `persons_log` rows therefore use `[ownerId, year, eventId, candidateId, sourceId]`.

The local archive decoder and personal formatter already supported event 143/144, but the new-row projection did not include them. The producer helper also omitted shared order tokens and recorded the two owners in candidate-first order.

## Repair

- Personal event records now receive unique history sequence values in native source-then-candidate call order.
- The `persons_log` projector accepts event 143/144 only when the owner is one of the distinct payload participants, the exact payload and year-prefixed input agree, the sequence is valid and unique, and the archive encoding is appendable.
- Imported rows remain in place; locally generated rows append in sequence order.
- The hash-pinned analyzer now checks the four personal writer receiver/call sites alongside the existing sect formatter and writer evidence.

## Evidence

- `person.txt` SHA-256: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- Event 143: X19/source receiver at `0x00B21BE4`, `person.addhistory` call at `0x00B21BEC`; X20/candidate receiver at `0x00B21C38`, call at `0x00B21C40`.
- Event 144: X19/source receiver at `0x00B21F68`, call at `0x00B21F70`; X20/candidate receiver at `0x00B21FBC`, call at `0x00B21FC4`.
- `scripts/analyze_native_sect_event143_144_history.py` verifies those call sites against the pinned build and writes `native-sect-history-events143-144-analysis.json`.
- `native-person-history-year-analysis.json` confirms the shared writer year prefix and `persons_log` row binding.

## Verification and limits

- Focused event 143/144 producer tests: PASS, 2/2.
- Focused archive projection and native-directory codec round-trip test: PASS, 1/1.
- Hash-pinned analyzer, JavaScript/Python syntax checks, and `git diff --check`: PASS.
- The full suite and controlled build 1.368 save/reload were not run. Native `.sa` acceptance, trigger/RNG parity, and rendered layout remain unverified; matrix row 15 stays partial.
