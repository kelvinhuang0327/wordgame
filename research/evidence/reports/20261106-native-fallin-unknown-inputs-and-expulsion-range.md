# Native fallin unknown inputs and expulsion Range validation

Date: 2026-11-06

## Bounded behavior

`fallIn` now returns an explicit unknown-input result when either sex or the relationship records needed by the native decision are missing. The native same-sex early return remains a no-draw no-op when both sex codes are known. `processNativePar0RelationshipsForDisciple` no longer converts incomplete relationship data into a zero-addition result.

Event 179 now stops after its known expiry decrement when the first `fallIn` result is unresolved. It does not consume the equipment-level roll, create or equip a gift, write event-179 history, or schedule the guest follow-up. A known same-sex pair still follows the verified no-draw path and can proceed to the gift branch.

The season summary now reports friendship counts only for known relationship outcomes. It labels unknown relationship inputs as unconfirmed and separates unresolved gift status from unresolved follow-up scheduling, so a completed gift is not described as unresolved when only the next event is unknown.

The expulsion boundary fixture now expects family 6 for a zero sample in `Random.Range(4.0f, 6.99f)`. The pinned Unity float-range formula is `min * r + max * (1 - r)`, so `r=0` yields 6.99 and truncates to 6. Evidence: `research/evidence/native-unity-rng-boundary-analysis.json` and `research/evidence/native-exile-action-analysis.json`.

## Verification

- `node --test --test-reporter=dot test/game.test.mjs`: pass.
- Focused event-179 gift, unknown-relationship, and follow-up-only UI regressions: pass.
- `node --check src/game.mjs`, `src/main.mjs`, `test/game.test.mjs`, and `test/ui.test.mjs`: pass.
- `npm test`: 984 passed, 0 failed, 0 skipped.
- The new regression verifies that incomplete event-179 relationship inputs preserve the expiry decrement and stop before reward RNG, gift, history, and follow-up. A separate par0 regression verifies an explicit unknown-input result without RNG consumption or friendship mutation.

## Remaining limits

This closes the bounded unknown-input handling, user-facing summary, and current regression coverage. It does not establish Unity's process seed or complete cross-system RNG order, the original app's live event-179 output, relationship dictionary enumeration parity, or overall social-system equivalence. Matrix rows 13 and 14 remain partial.
