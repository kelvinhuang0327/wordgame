# Combat reward ledger test fixture alignment

Date: 2026-11-06

## Finding

The two current-tree combat reward tests expected victory while their known native float dictionaries omitted `atk`. The hash-pinned `root.ccrect0` analysis establishes that settlement reads `root.floats["atk"]`; a present dictionary with no such key returns the native zero default. The pending dispatch attack is only a fallback when there is no native float dictionary. With a zero attack denominator, the current settlement calculation correctly produces a defeat, so those fixtures did not reach the reward branch they intended to test.

## Change

The reward-ledger fixtures now include an explicit `atk: 10000` settlement snapshot while continuing to omit the resource reward keys under test. A separate regression covers the known-map/missing-`atk` case and asserts the zero-default defeat result. No gameplay implementation was changed.

## Verification

- Focused reward-ledger and missing-`atk` selection: 3 passed, 0 failed.
- `node --check test/game.test.mjs`: passed.
- `npm test`: 972 passed, 0 failed, 0 skipped.

## Remaining limits

This corrects the test preconditions and protects the mapped missing-key behavior. Native Unity RNG parity, controlled original-app combat victory/defeat replay, battle UI timing, and rendered-output parity remain unresolved; the combat row stays partial.
