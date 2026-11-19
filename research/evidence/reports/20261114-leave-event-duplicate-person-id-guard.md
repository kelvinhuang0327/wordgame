# Leave-event duplicate-person ID guard

Date: 2026-11-14 (Asia/Taipei)

## Finding

The same-build `dns.persons` and `dns.persons0` fields are `Dictionary<Int32, person>` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs`). The local leave-event path iterates `game.disciples`, an array; if a local roster is mutated to contain the same ID twice, the same logical native person can be processed twice. Before this repair, event 69 could decrement both timers and apply return, equipment, and history effects to the ambiguous source.

## Repair

`advanceNativeLeaveEvent` now requires the source ID to occur exactly once in the roster and that the unique entry be the source object. Ambiguous or absent identity returns `leave-event-source-identity-unknown` before setting change flags, decrementing the timer, consuming RNG, or writing effects/history.

## Verification and limits

- Added an event-69 regression with a duplicate ID; it verifies both entries remain unchanged and no personal or sect history is emitted.
- `node --test --test-reporter=spec test/game-event71.test.mjs`: 28 passed, 0 failed.
- This protects the local array-to-dictionary identity boundary; it does not establish how build 1.368 handles corrupt duplicate serialized person rows or verify native save/reload behavior.
