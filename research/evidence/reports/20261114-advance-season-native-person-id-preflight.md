# Advance-season native person ID preflight

Date: 2026-11-14 (Asia/Taipei)

## Finding

Build 1.368 stores persons in `dns.persons`, a `Dictionary<Int32, person>` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs`). The local season step mutates the roster and many shared systems while iterating an array. If local IDs are duplicated, later ID-based lookups and native dictionary-order projections cannot identify one valid native person namespace.

## Repair

`advanceSeason` now validates that every current roster ID is a nonnegative signed Int32 and unique before any xun processing. An invalid namespace returns `unknown-person-roster` without changing the game or consuming RNG. Valid rosters follow the existing season path.

## Verification and limits

- Added a duplicate-ID regression that deep-compares the full game before and after the rejected tick and verifies zero RNG draws.
- New preflight regression: 1 passed, 0 failed; 541 filtered.
- `advanceSeason`-focused `test/game.test.mjs` group: 35 passed, 0 failed; 507 filtered.
- This is a defensive local boundary for malformed in-memory state; native behavior with corrupted files and normal original-app xun output remain unverified.
