# Event 59 unresolved RNG boundary

Date: 2026-11-13

## Finding

The mapped event-59 path can consume a friend selector and compensation draw before returning an unresolved result, and its breakup draw occurs after it writes money and history. `advanceSeason` previously exposed the post-history RNG failure but proceeded to later recruitment gates on the same shared stream. The earlier selector and compensation failures also did not report how many provider samples they had consumed.

## Change

`advanceNativeGuestEvent59` now counts its selector, compensation, and post-history sample calls. Outcomes that become `unknown-inputs` after at least one draw, or `partial-posthistory-rng-unknown`, stop `advanceSeason` before later adday routes. Known prefix effects remain intact: the post-history case retains the debit and both history writes; the invalid selector case does not create those effects. Missing inputs before any event-59 draw do not stop unrelated adday work.

## Focused verification

- `node --test --test-name-pattern='event 59 rejects invalid raw friend-selection samples|advanceSeason exposes event 59 partial post-history RNG outcomes|advanceSeason stops after event 59 consumes an invalid friend selector sample|advanceSeason consumes event 59 randomness before the later automatic-recruitment gate' test/game.test.mjs` — PASS 4 selected tests, 0 failures. Covers draw accounting at selector failure, the post-history known prefix, stopping later roster processing, and the normal event-59-to-recruitment order.
- `node --check src/game.mjs test/game.test.mjs` — PASS.
- `git diff --check` — PASS.

No full suite or controlled build 1.368 replay was run. The Unity RNG seed/state and original-app output remain unverified. The replica matrix notes this boundary under rows 1, 13, and 19; it does not mark them closed.
