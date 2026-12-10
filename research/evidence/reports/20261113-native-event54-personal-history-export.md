# Native event 54 personal-history export

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned `person.adday` instruction stream contains an event-54 personal writer: the caller stores event ID 54, loads the created person's family code and ID, then calls `person.addhistory` with X19 as owner. The following sect writer emits event 54 with the source ID, family code, and created-person ID. Its call order is personal history first, sect history second. The shared `person.addhistory` method prefixes the current native year in `persons_log`.

The same B14344 tail first calls `person.setenemy(createdPersonId)` on the source at `0x00B146A8`. The separately hash-pinned setter at `0x00B4066C` checks source and target enemy/friend lists independently, conditionally adds each enemy edge, and marks both records changed when the target and lists resolve. The prototype already applies this reciprocal effect when its relationship snapshots are authoritative. This establishes the mapped effect for this creator tail; it does not establish the trigger frequency or full RNG order.

## Repair

- The local fallback-guest producer now marks the personal event-54 payload offset and its source/created-person identities, and assigns a shared sequence.
- The archive projector emits `[sourceId, year, 54, familyCode, createdPersonId]` only when the owner, payload metadata, known year, sequence, family-code range supported by the decoder, and appendable archive format all validate.
- Existing event-54 decoding and personal-history rendering are reused.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` contains the event-54 writes at `0x00B146D4–0x00B14784`; its SHA-256 matches the pinned person/adday corpus (`e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`).
- `research/evidence/native-legacy-creation-analysis.json` pins the B14344 `setenemy` call and event-history writer order; `research/evidence/native-exile-outcome-analysis.json` pins the independent reciprocal-list behavior of `person.setenemy`.
- The event-54 formatter analysis pins the family/name resource order; the event-83 person/adday analysis pins X19/X20 source/candidate register roles in the same method.
- `research/evidence/native-person-history-year-analysis.json` pins the shared year-prefix and persons_log row construction.

## Verification and limits

- `test/native-archive-view.test.mjs`: PASS, 84/84 on the current tree. The event-54 projection case checks the source owner, malformed owner, missing sequence, unsupported family code, decoder/save validation, rendering, codec round-trip, and source immutability.
- Focused B14344 fallback-guest producer regression: PASS, 1/1. Syntax checks and `git diff --check`: PASS.
- The full suite and controlled build 1.368 comparison were not run. Creator RNG parity, native event frequency, original-app archive acceptance, and rendered layout remain unresolved; matrix rows 4, 13, and 15 stay partial.
