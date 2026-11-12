# Native persons0 order and work-ledger disclosure

Date: 2026-11-10 (Asia/Taipei)

## Scope

This increment records current-tree behavior affecting replica-matrix rows 10, 20, 21, and 27.

- Imported native W5/W6 work slots display the exact `getProductionXunCosts` material debit for each target, including the paired `danNspeed`/`rockNspeed` ledger debit used by `cwtime`. This is a disclosure of the modeled ledger calculation; it does not establish original-app inventory conversion or UI parity.
- Event 55, 65, and 70 candidate paths stop before ambiguous multi-candidate effects when `persons0` Dictionary slot order has not been proven. Singleton and empty candidate results remain order-independent.
- The event-70 result label now describes proven native Dictionary slot parity without incorrectly saying the proof is dense-import-only.
- A sparse-load integration regression applies the mapped `root.loadgame` repair for imported IDs `[0, 2, 4]`, verifies the resulting insertion-slot order `[0, 2, 4, 1, 3]`, then resolves event 70 with two eligible candidates. The first fails its 30% roll and the second is selected, proving the modeled scan consumes candidates in the pinned slot order for this supported no-intervening-mutation case.
- A second sparse-load regression routes event 55 through `advanceSeason`. Its scan visits imported IDs 2 and 4 before repaired IDs 1 and 3; ID 2 fails its 0.01 threshold and ID 4 is selected at the 0.5 threshold.
- A third sparse-load regression routes event 65 through `advanceSeason` with the same insertion order. The ID 2 candidate's roll equal to 0.3 is rejected by the strict comparison; ID 4 is then selected by a 0.099 roll against 0.1, before the repaired placeholders are scanned.

The native-order basis remains the hash-pinned `native-event70-candidate-iteration-analysis.json`: the IL2CPP Dictionary enumerator scans active backing `Entry[]` slots by ascending index; load repair inserts each missing target after its temporary creator slot is removed. `hasProvenNativePersons0Order` additionally requires a valid applied repair plan, exact roster order, complete eligibility flags, and no post-repair insertion or reordering.

## Verification

- Focused event 55/65/70 regressions: exit 0.
- `node --test --test-reporter=spec --test-name-pattern='matches the prototype primary tabs and keeps secondary routes reachable' test/ui.test.mjs`: 1 pass, 123 skipped by name filter. This test includes the imported W5/W6 debit-label assertions.
- `node --test --test-reporter=spec --test-name-pattern='advanceSeason preserves proven persons0 slot order after sparse native load repair' test/game-event71.test.mjs`: 1 pass, 24 skipped by name filter.
- `node --test --test-reporter=spec --test-name-pattern='advanceSeason carries sparse-load persons0 order proof into event 55 scanning' test/game.test.mjs`: 1 pass, 412 skipped by name filter.
- `node --test --test-reporter=spec --test-name-pattern='event 65 scans proven sparse-load persons0 slots before the repaired placeholders' test/native-event65-expiry.test.mjs`: 1 pass, 13 skipped by name filter.
- `npm test`: 1003 pass, 0 fail, 0 skipped; Node v20.19.5; 2026-11-10 07:43 Asia/Taipei.
- Source and relevant test SHA-256 values:
  - `src/game.mjs`: `3e0bc4a40bd90ffe4374dcee22c6c6bc3df0183bee2c820b0eeea2e9dacc9060`
  - `src/main.mjs`: `a29cef050e578876e2eb1cbe56d893daf010d562391bd70e7de044666b2dd3d5`
  - `test/game-event71.test.mjs`: `128682e936c87f058a3433120c015c3348b108e1af2a0576ad026373f573d1c4`
  - `test/game.test.mjs`: `50bf4e6f0c8520a2fe2093de8f0230400049399ccb5b38c7f4540e9541c05acc`
  - `test/native-event65-expiry.test.mjs`: `0c6e3d5d0b1331b2c7b0b41211b15ff6dfbab178c039bb8444a0f59f511fb704`
  - `test/ui.test.mjs`: `cbf95b8720cb2d30f057db5de589c1debeccb74124312605efd67530b0601c52`

## Remaining limits

- These regressions prove prototype behavior only. No controlled original-app event 55/65/70 replay, rendered-output comparison, or generated `.sa` acceptance was performed.
- Unity global RNG seed/state and cross-system draw order are not stored in the imported save; creator secondary fields remain partial.
- Sparse order is proven only for unique all-live source rows followed by the exact load-repair insertion sequence, with no later dictionary mutation. Arbitrary `Remove`/reinsert history remains unknown.
- Event 55 and 65 now avoid inventing a multi-candidate result where order provenance is absent, but their remaining candidate fields, RNG, and original runtime outputs are still partial.
- Row 10 still lacks controlled native comparison for role refresh timing, visible inventory synchronization, and all W3–W6 settlement outcomes.

The full suite passing does not close these matrix rows or establish overall gameplay equivalence.
