# Secret-realm invalid reward RNG guard

Date: 2026-11-10 (Asia/Taipei)

## Scope

Replica matrix row 8, secret-realm reward settlement for both the local
estimate path and imported native W2 `cwtime(2)` slots.

## Verified behavior

- Each mapped `work2reward` pair is sampled independently with native float
  `Random.Range(0, 2)` semantics.
- Non-number, non-finite, and out-of-range injected samples are reported as
  unknown and do not grant a coerced amount to that reward's resource ledger.
- Other independent valid reward pairs continue in their recovered order.
- Imported W2 slot settlement still records completed progress and propagates
  unknown reward details to the exploration result and user-facing completion
  message.

## Verification

Command:

```text
node --test --test-reporter=spec --test-name-pattern='secret-realm invalid reward RNG|imported W2 completion carries invalid reward RNG' test/game.test.mjs
```

Result: 2 selected tests passed, 0 failed; 432 unrelated tests were skipped by
the name filter. The local-estimate test covers `null`, a numeric string,
boolean, `NaN`, and values below/above the native range. It compares valid
later rewards and balances with a control case. The imported-W2 test confirms
that an invalid sample does not credit resource ID 0 and that unknown reward
status survives slot settlement.

The current source already contained the guard and focused regressions; this
increment records their current-tree result. The full suite was not run during
this increment.

## Remaining gap

This verifies the prototype guard only. Unity RNG seed/state and cross-system
draw order, exact original-app reward amounts, UI refresh timing, and native
save/reload acceptance remain unresolved. Matrix row 8 stays
`PARTIAL_PLAYABLE_ESTIMATE`.

## Source hashes at invalid-RNG check

- `src/game.mjs`: `9d9c87147db262ea29fde1d4f300a26fbe2ae6217f62abc025b11661685a0827`
- `src/main.mjs`: `4d50978b83c25cb09b1dc1e31589fb0e9a711a38ef08a942472f37fe793f979b`
- `test/game.test.mjs`: `f26e534965450eb973d3545d79fec1d06e9d3e88ad13c91d53062502d34abcf6`

## Follow-up: fresh native reward projection

The current-tree `advanceSeason` path for a fresh native-start game was also
checked. A completed local-estimate expedition now has a regression proving
that the mapped money/grass0/rock0 writes appear in `nativeFloats`, the saved
`nativeSaveMaps.floats`, and the visible `stones`/`herbs`/`ore` projections.
A UI regression reloads that save and checks the three balances in the
resource panel. This verifies the secret-realm reward path only; it does not
prove synchronization for every other fresh-game system.

Focused results after the follow-up:

- Game: the invalid-sample fallback test, imported-W2 propagation test, and
  fresh-native persistence test pass 3/3 (432 unrelated tests skipped).
- UI: fresh-native reward balances persist and render in the resource panel,
  1/1 passed (127 unrelated tests skipped).
- `node --check test/game.test.mjs` and `node --check test/ui.test.mjs`: pass.
- Full suite and controlled original-app comparison: not run.

Updated test hashes:

- `test/game.test.mjs`: `1877aa8870616cc20aab780ce75659384a06ad9da5c2a44f99abb193c03f1066`
- `test/ui.test.mjs`: `5dc34c53883e9c7f91e260efd5a73276de1a2b65cbdfc1816524dd409fc2291f`
