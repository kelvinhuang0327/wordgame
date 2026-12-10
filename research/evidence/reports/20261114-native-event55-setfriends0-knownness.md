# Native event-55 setfriends0 knownness

Date: 2026-11-14 (Asia/Taipei)

## Scope

Replica matrix item 21, Native guest event 55 expiry.

## Evidence

- `research/evidence/native-guest-event55-expiry-analysis.json` is hash-pinned to build 1.368/4 and maps the event-55 shared path, including the reciprocal-friend roll, strict 0.01 first-friend replacement route, and the later equipment-level/gift path.
- `research/evidence/native-lifespan-pill-analysis.json` pins `person.setfriends0`: it removes the receiver's first `friends` entry and removes one reciprocal ID from that old friend's `refriends` list when present.
- The local native-save importer can preserve an explicit unknown marker even when a normalized relationship array exists. Array shape alone is therefore insufficient evidence for this reciprocal removal.

## Repair

At the event-55 replacement call, the prototype now runs the shared `setfriends0` input validator before changing either relationship list. If the old friend's reciprocal list is unknown, it skips only that uncertain replacement, retains the earlier known relationship prefix, and continues the already-mapped equipment, history, and guest-follow-up path using the consumed RNG sequence. The result reports `expiry-effect-unresolved` with the precise input status.

`advanceSeason` now stops later adday processing when event 55 returns unresolved before its random-order tail, unless the event result explicitly confirms that the tail and guest follow-up completed with known RNG order. A known partial relationship result can therefore continue; an early event-55 exit cannot shift the shared stream for later people.

## Verification

- Focused `test/game.test.mjs` selection matching `event 55`: 17 passed, 553 unrelated cases skipped.
- The added regression forces the 0.01 replacement route with an explicitly unknown old-friend refriends list and confirms the relation is preserved while later equipment and event-55 history effects still run.
- An `advanceSeason` regression confirms an early event-55 exit stops the shared RNG stream and marks later residents as skipped.
- Expanded event-34/event-55/longevity-pill selection: 45 passed, 527 unrelated cases skipped; this also confirms a completed partial relationship path reports `randomOrderKnown: true`.

## Remaining scope

Unity global RNG parity, per-save candidate enumeration parity, controlled original-App behavior, and rendered history remain unverified. Matrix item 21 remains `PARTIAL_MODELED`.
