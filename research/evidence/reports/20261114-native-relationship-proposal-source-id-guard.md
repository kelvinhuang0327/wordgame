# Native relationship proposal source ID guard

Date: 2026-11-14 (Asia/Taipei)

## Finding

Build 1.368 stores persons in `Dictionary<Int32, person>` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs`), while the prototype exposes a roster array. Event 78 and event 81 resolve participants by native ID; with duplicate local IDs, an object-reference check against the first array match does not prove that the supplied source uniquely represents the native person. Event 78 also previously initialized its proposal queue before resolving that ambiguity; event 81 could begin relationship cleanup for a first duplicate.

## Repair

Both proposal handlers now require exactly one roster object for the source ID and require it to be the supplied source. Event 78 returns before queue changes or RNG; event 81 returns before relationship cleanup or RNG.

## Verification and limits

- Added duplicate-source regressions for event 78 and event 81, checking zero RNG draws, no prompt, and no relationship cleanup.
- Duplicate-ID regressions: 2 passed, 0 failed; 536 filtered.
- Event-78/event-81-focused `test/game.test.mjs` group: 13 passed, 0 failed; 529 filtered.
- This is a local array-to-Dictionary identity boundary. Corrupt duplicate-row behavior and controlled original-app event/save parity remain unknown.
