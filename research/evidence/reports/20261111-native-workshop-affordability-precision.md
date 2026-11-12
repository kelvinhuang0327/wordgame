# Native workshop per-xun affordability precision

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica matrix row 10, fresh-game estimated workshop settlement in
`consumeProductionXunCosts`, including shared resource balances and the
Single-precision per-xun recipe costs.

## Native evidence

- The build 1.368/build 4 `root.cw5speed` analysis shows that configured W5
  workers are capped by the available `grass0` balance before the input debit
  and output credit. Its per-worker rate and multiplication use float32.
- The pinned `root.cwtime` analysis states that each `dancost`/`equipcost`
  amount is divided by its selected `worktime` in Single precision before the
  per-xun debit.
- The pinned `mydicfloat.get_Item(System.String)` method returns `System.Double`.
  Thus a Single-precision debit can leave a small, real Double-ledger remainder;
  rounding that remainder to zero would be an unsupported normalization.

Sources: `research/evidence/native-work-system-analysis.json`,
`research/evidence/native-work-system-ghidra-disassembly.txt`, and
`.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/mydicfloat.txt`.

## Change and regression coverage

- Fresh-game per-xun affordability now uses the recovered strict full-cost
  comparison and truncating affordable-count rule. A balance of `0.999999`
  cannot pay a float32 unit cost of `1`, cannot be debited, and earns no
  estimated production progress.
- The two-target completion fixture now supplies `0.17` of its shared resource;
  its two float32 recipe costs sum to slightly more than the decimal value
  `0.16`, so the former fixture was underfunded under the strict gate.
- The retained-map herb/workshop regression now expects the exact Double
  remainder `0.01 - float32(0.01)` after the native Single debit.

## Verification

- Focused command: `node --test --test-reporter=spec --test-name-pattern='same-xun herb production|automatic workshop|native workshop' test/game.test.mjs`
- Focused result: 8 passed, 0 failed, 429 unrelated tests skipped.
- Full command: `npm test`
- Full result: 1,041 passed, 0 failed, 0 cancelled, 0 skipped.
- `src/game.mjs` and `test/game.test.mjs` source hashes are recorded in
  `research/evidence/validation.json` under
  `native_workshop_xun_affordability_precision_20261111`.

## Limits

This closes the prototype regression for the estimated one-xun affordability
boundary only. It does not establish native runtime parity, full work/economy
completion, cross-system RNG parity, or original-app save/reload acceptance.
Replica matrix row 10 remains `PARTIAL_MODELED`.

## 2026-11-12 current-tree revalidation

The focused per-xun affordability/workshop selection was rerun against the current source tree:

- `node --test --test-reporter=spec --test-name-pattern='same-xun herb production|automatic workshop|native workshop' test/game.test.mjs`: **6 passed, 0 failed, 450 skipped by name filter**.
- No source change was needed for this revalidation. It confirms only the existing local affordability and settlement regressions; native runtime parity and the other row-10 gaps remain open.
