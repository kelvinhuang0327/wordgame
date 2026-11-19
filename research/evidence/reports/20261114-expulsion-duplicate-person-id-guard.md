# Expulsion duplicate-person ID guard

Date: 2026-11-14 (Asia/Taipei)

## Finding

The native person store is an ID-keyed `Dictionary<Int32, person>` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs`), but the local expulsion action resolved an ID with `getDisciple`, which returns the first matching array entry. A duplicate local ID could therefore make a user-confirmed expulsion mutate an ambiguous person before any native identity check.

## Repair

`expelDisciple` now rejects an ID with multiple matching roster entries and returns `ambiguous-person-id` before RNG, lifecycle setters, equipment ownership, job cleanup, relationship effects, or history/log writes. A single match follows the existing path.

## Verification and limits

- Added a regression that snapshots the roster, equipment, save maps, and log and verifies all remain unchanged with zero RNG draws.
- Duplicate-ID case: 1 passed, 0 failed; 538 filtered.
- Expulsion-focused `test/game.test.mjs` group: 18 passed, 0 failed; 524 filtered.
- This guards the local action boundary; behavior for corrupted duplicate-ID saves and controlled native expulsion output remain unverified.
