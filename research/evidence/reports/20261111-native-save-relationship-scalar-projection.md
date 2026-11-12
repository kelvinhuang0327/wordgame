# Native save relationship scalar projection

Date: 2026-11-11 (Asia/Taipei)

## Native evidence

The pinned build 1.368/build 4 `person.cs` declares `enemy0`, `par0`,
`master`, `father`, and `mother` as `Int32` fields at offsets `+0x40`,
`+0x5C`, `+0x98`, `+0x9C`, and `+0xA0`. The matching `person.txt` shows
`setmaster`, `setfather`, and `setmother` storing their arguments to those
fields. When their target record and corresponding `apprentices` or
`children` collection resolve, those methods update the collection and set
`onchange=true` on the source and target records. Separate hash-pinned event
analyses map direct `enemy0` and `par0` writes on newly created people.

The importer already maps these IDs into `enemy0`, `par0`, `masterId`,
`fatherId`, and `motherId`. It records `nativeMasterKnown` for a valid master
field and only sets `nativeRelationshipsKnown` when the full relationship
record is valid. Before this increment, the archive scalar projection did
not copy these relationship IDs back to the decoded live-person row.

Pinned source hashes:

- UnityFramework: `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`
- `person.cs`: `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`
- `person.txt`: `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`

## Projection change

The live/death archive scalar projection now copies existing `master` only
when `nativeMasterKnown` is true. It copies existing `enemy0`, `par0`,
`father`, and `mother` only when the full native relationship state is known.
Each field must be an Int32 ID of at least `-1` on both sides. Absent source
fields, unknown state, malformed values, and invalid local IDs remain
untouched.

This scalar overlay does not infer `onchange` merely because an ID differs.
The projection retains the existing native dirty-bit value unless another
known setter/list operation or an explicit local native dirty marker supplies
that side effect. Source archive rows remain immutable.

## Verification

- Focused regression: `node --test --test-reporter=spec --test-name-pattern='known master and parent IDs' test/native-archive-view.test.mjs` — 1 passed, 57 skipped.
- `node --check src/native-archive-view.mjs` and `node --check test/native-archive-view.test.mjs` — passed.
- `npm test` — 1054 passed, 0 failed, 0 cancelled, 0 skipped (Node v20.19.5).
- The regression checks known relationship-scalar changes in live rows and a new death snapshot, independently known master with incomplete relationship state, unknown omitted fields, invalid IDs, source immutability, and native directory codec round-trip.

This verifies bounded prototype archive projection for existing archive rows
only. Newly created people without an imported native row are not appended by
this projection. Original-app `.sa` load/re-save acceptance, complete
relationship mutation semantics, and overall gameplay equivalence remain
unverified; matrix row 15 remains partial.
