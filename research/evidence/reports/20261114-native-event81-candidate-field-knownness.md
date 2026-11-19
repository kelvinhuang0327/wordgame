# Native event-81 candidate field knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

Hash-pinned build-1.368 analysis records the event-81 scan reads: candidate level, `checklive`, the source enemy list, type-2 kinship, candidate master, friends, tags, sex, partner, and age. Before appending a prompt, the handler also checks candidate sex, partner, and guest, then calls `setfriends0` on both people. That relationship write consumes parent IDs, family code, and the source/candidate friend, refriend, and enemy lists.

The prototype previously rejected every candidate unless its full relationship snapshot was complete. That snapshot also covers unrelated fields, so exact known values for the event-81 reads could not reach the mapped scan. The ancestry helper also treated normalized parent-ID defaults as known even when a traversed parent had an explicit unknown marker.

## Repair

- Event-81 candidates now require knownness for the fields read by its scan and append path, including the exact lists used by `setfriends0`; incomplete child, apprentice, or other unrelated relation data no longer rejects a candidate by itself.
- The shared person-list knownness helper now handles `refriends` and local `enemies` using their exact native provenance (`enemy` in the imported row), so event-81, event-78, and related routes can use independently known lists without treating an incomplete aggregate relationship snapshot as proof of unknown data.
- Event-113 `blankfriends` now requires a known source friend list and known reciprocal refriends lists before it changes `onevent`, queues a prompt, or removes relationships.
- Event-65 fallback now requires independently known source/candidate friend lists before using an empty-list gate or applying `setfriends` effects.
- The shared `setfriends` input gate now checks known parent/enemy/family fields and exact consumed lists, so constructor-default `-1` parent projections cannot authorize relation writes when their imported provenance is explicitly unknown.
- `setfriends0` also checks the old friend's exact refriends provenance before removing that friend; an unknown normalized empty list now stops the event65 replacement prefix.
- Event-34 refriend selection now checks the selected candidate's exact friend-list provenance before treating it as nonreciprocal and deleting the source refriend; its fallback checks the source enemy and candidate friend lists the same way.
- The shared guest-expiry list gate now delegates to the same field-specific validator, so an explicit unknown marker or malformed native ID list cannot be overridden by the mere presence of a raw array; the validated legacy plural `enemies` alias remains supported.
- Native-save import now carries separate father and mother knownness from the serialized Int32 fields.
- Native-save import now also records valid `refriends` list provenance independently; local prototype save/reload preserves that marker even when another relationship list remains unknown.
- The kinship helper checks parent-field knownness at each record it traverses. It returns unresolved when an ancestor’s parent field is explicitly unknown.
- The source cleanup prefix and source completeness gate remain in place. Unknown candidate fields still stop before prompt writes.

## Evidence

- `research/evidence/native-autorecruitment-analysis.json` contains the event-81 candidate checks, type-2 predicate, `getpe` lineage rules, append gates, and `setfriends0` ordering.
- `research/evidence/native-event81-113-prompt-analysis.json` pins the prompt payload, callbacks, and source hashes for the build-1.368 methods.
- The pinned `person.txt` and `root.txt` ISIL inputs are SHA-256 `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be` and `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a`; `person.cs` field offsets are pinned to `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`.
- The importer retains the raw live-person row in `nativeImportedRecord`; `nativeFatherKnown` and `nativeMotherKnown` state whether each corresponding serialized scalar is a valid relationship ID, and `nativeRefriendsKnown` states whether the serialized refriends list contains only valid IDs.

## Verification and limits

- `test/native-event81-producer.test.mjs`: 24/24 passed, including candidates with independently known consumed fields/lists, explicit unknown refriends/enemy list stops before writes, and a traversed parent with an unknown parent field.
- `test/native-save-import.test.mjs`: 112/112 passed.
- `test/native-event113-scheduler.test.mjs`: 26/26 passed, including source-friend and reciprocal-refriends unknown-data stops before event-113 writes.
- `test/native-event65-expiry.test.mjs`: 22/22 passed, including unknown candidate friend-list, parent-ID, and old-friend refriends provenance stops before relation/history writes.
- Event-56 malformed imported enemy-list regression passed, stopping before its selector or history writes.
- `test/game.test.mjs` event-34 selection: 15/15 passed, including preservation of a refriend when the selected candidate friend list is unknown.
- Focused `test/game.test.mjs` guest expiry selection for events 34, 55, 56, 58, 61, 62, 65, and 66 passed after tightening the shared list gate.
- Focused event-78, spouse, and event-118 routes: 13/13 passed (548 unrelated tests filtered). Save/reload coverage also asserts that `nativeRefriendsKnown` survives while malformed master/friends data remains unknown.
- Event-58 selection: 15/15 passed, including a malformed imported refriends row that remains unresolved instead of being treated as an empty list.
- `node --check` and scoped `git diff --check` passed.
- Controlled build-1.368 App replay was not available. Event-81 Unity RNG preselector order and original-App output remain partial; this local correction does not establish overall social-relations equivalence.
