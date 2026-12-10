# Separate secret-realm and combat reward evidence

Date: 2026-11-13 (Asia/Taipei)

## Finding

The secret-realm path `root.cwtime(type: 2)` iterates `dns.work2reward[2][target]`. Its hash-pinned analysis explicitly limits that settlement to `work2reward` and says it does not establish `fightreward` settlement. `fightreward` is a separate `root.ccrect0` combat path, tracked under replica-matrix row 12.

## Current implementation evidence

The prototype's combat settlement applies `dns.fightreward` pairs through `grantNativeFightReward`, preserving the native float ledger writes, including zero-amount key materialization. Its focused regression verifies the people float balance remains separate from `ints.peoples` and `ints.waimen`. The separate secret-realm work2reward path has its own reward-key mapping and regression coverage.

## Matrix correction

Removed the stale `fightreward ledger writes and caps` phrase from row 8. Row 8 now retains the unresolved items that belong to secret-realm exploration, including W2 reward runtime parity, fresh-ledger synchronization beyond the verified expedition path, Lock Tower settlement, and original-app comparison. Row 12 continues to track possible indirect/runtime-only interaction between fightreward ID 1 and the population aggregate.

## Evidence and limits

- `research/evidence/native-secret-realm-workflow-analysis.json` scopes `work2reward` to `cwtime(type: 2)` and explicitly separates `fightreward`.
- `research/evidence/native-combat-settlement-analysis.json` hash-pins the combat reward pair iteration and float-ledger write path.
- `test/game.test.mjs` covers combat reward ledgers, including the distinction from the population and outer-capacity values.
- No combat source code changed in this correction. Original-app indirect interactions and controlled runtime output remain unverified; rows 8 and 12 remain partial.
