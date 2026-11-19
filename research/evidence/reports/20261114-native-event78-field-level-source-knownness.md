# Native event-78 field-level source knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The source gate for `person.adday` event 78 reads specific native fields: `partner`, `master`, `_level_l`, `enemy0`, tags, friends, and refriends. The prior replica additionally required the coarse `nativeRelationshipsKnown` marker before consuming either event-78 roll. That marker summarizes a broader relationship snapshot; a false value does not prove every field used by this event is unknown.

Hash-pinned build-1.368 evidence is recorded in `research/evidence/native-adday-pet-generation-analysis.json` and `research/evidence/native-partner-history-analysis.json`. The relevant `person.txt`, `root.txt`, and `UnityFramework` SHA-256 values are respectively `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`, `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`, and `4f01ac0b200fd631607de2e972483898a17868eb35ad4ef827d6bec96b65d95a`.

## Repair

- The event-78 source preflight now requires the exact consumed fields: a known partner, master and enemy0 with field provenance, an integer native level, and known tags/friends/refriends lists. It no longer rejects solely because unrelated relationship fields are incomplete.
- Missing or explicitly unknown required fields still stop before RNG. The tag-13 threshold remains unresolved at its mapped compare and keeps its existing fail-closed behavior.
- The first increment left the candidate scan on the coarse relationship marker. The 2026-11-14 follow-up now checks the fields consumed by the hash-pinned candidate scan individually: partner, age, master, fami, tags, and guest (used by the event payload). Explicitly unknown required fields still stop before writes.
- Candidate IDs now also require a unique local roster match before event-78 prompt writes; duplicate IDs remain unresolved rather than selecting the first array entry.
- The mapped event-142/145 spouse prefix had the same aggregate-marker issue for source and candidate friend lists. Those reads now use the specific friend-list knownness markers, while explicit unknown markers still stop at the source or candidate read boundary.
- A clean founder with constructor-known event-78 values now consumes the two mapped event-78 gates and reaches event 81, where missing sex remains unresolved after the known cleanup prefix.
- The event-63/64 fixture now carries explicit source-field knownness so capture tests reach the event route in native roster order.

## Verification

- Nine focused cases pass across event-78 field knownness, fresh-founder event81 reachability, event-63 expiry/capture, type-1 defense injury/death, and event-64 relationship/RNG outcomes.
- The event-78-focused game selection passes 12/12 tests (548 filtered). Regressions cover scheduling from field-known source/candidate records whose aggregate relationship markers are both false, safe stops for explicitly unknown source guest or candidate master/fami/guest, and duplicate candidate-ID rejection before prompt writes.
- The event-142/145 regression passes with both aggregate relationship markers false and known friend lists, reaching the unresolved event-145 threshold after the two mapped draws; explicit unknown source/candidate friend markers stop at their respective reads.
- Full `test/game.test.mjs`: 509/526 pass and 17 fail. The remaining failures are in secret-realm exploration and other guest/event routes; they have not been triaged in this increment.
- `node --check` and `git diff --check` pass for this increment.

## Limits

This is a local source-model correction supported by the pinned static callsite and focused regressions. It does not establish native-App rendering, RNG stream parity, or build-1.368 save/reload acceptance. Matrix rows 13 (Social relations), 19 (Native auto-recruitment event51), and 11 (Guard formation and defense) remain partial.
