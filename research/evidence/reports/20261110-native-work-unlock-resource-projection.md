# Native work unlock resource projection

Date: 2026-11-10 (Asia/Taipei)

## Scope

Replica matrix row 10, the `root.unlockma` W3/W4 material-unlock path and the
`root.showcrect1>b__15` work-building purchase path.

## Finding

Both transactions wrote the changed grass/rock balance directly into the live
float map and saved float map. They refreshed `resources.herbs` or
`resources.ore` only for `grass0`/`rock0`; nonzero-index materials did not pass
through the shared resource projection and could leave `resources.nativeItems`
stale after an unlock.

Fresh native `createGame(..., { initialTraits: [] })` state has a live empty
`nativeFloats` record (`{}`), alongside the saved native float map. The
regression models a consistent imported/current state by setting both ledgers
before invoking the callbacks.

## Change

Both unlock callbacks now write the debit through `setNativeFloatLedgerValue`.
That helper synchronizes the live and saved float maps, maps `grass0..grass7`
and `rock0..rock7` to resource IDs 2..9 and 10..17, and refreshes the base
`herbs`/`ore` projections for index zero. Existing native flags and building
level writes remain in their recovered callback order after a successful
float-ledger update.

The regression covers the building debit and all 16 W3/W4 material keys,
checking the live balance, saved balance, visible `nativeItems` entry, and
base `herbs`/`ore` projection where applicable.

## Verification

Command:

```text
node --test --test-reporter=tap --test-name-pattern="native workunlock building callback charges|fresh native work unlocks mirror|native W3/W4 material lock flags and one-unit unlock transactions" test/game.test.mjs
```

The original unlock-only selection passed 3/3 (433 unrelated tests skipped).
After the full suite exposed an outdated W2 expected object shape, that
expectation was aligned with the existing empty `rewardUnknowns` result. The
combined W2/unlock selection then passed 4/4 (432 unrelated tests skipped).
`npm test` passed 1034/1034 with no failed, cancelled, or skipped tests.
`node --check src/game.mjs` and `node --check test/game.test.mjs` passed.
`python3 scripts/analyze_native_createquip_rng.py` passed after its whole-file
source pins were refreshed; it verified eight native RNG call sites, 667
instructions, six prototype comparisons, and five focused test cases. This
does not verify an original-app work unlock replay or native save acceptance.

## Remaining gap

This verifies prototype ledger projection for the two unlock callbacks. It does
not verify original-app button visibility/click timing, W2-W6 work output,
unknown W6 equipment RNG, other resource-writing paths, or native save/reload
acceptance. Replica matrix row 10 remains `PARTIAL_MODELED`.

## Source hashes

- `src/game.mjs`: `a261b5c479f06be8f8598d768381e27fb868408dc1acb9795a5ea2ce4a45124b`
- `test/game.test.mjs`: `468d0dbd5b2e51d759987627d68571d8a84e23f5e199ec3e96faccfae3056bcb`
