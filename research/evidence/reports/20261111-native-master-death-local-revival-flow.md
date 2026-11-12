# Native sect-master death and local revival flow

Date: 2026-11-11 (Asia/Taipei)

## Current implementation

The hash-pinned `job1dead` producer and handler now feed a local FIFO modal
with the native age-based choice, replacement, and new-cycle branches. When
the selected local item is the supported longevity pill, the confirmation
consumes slot 1, restores the sect master through the mapped local effects,
persists personal event 93, and closes the modal. The local UI and game-state
paths are implemented in `src/main.mjs` and `src/game.mjs`.

The ordinary death branch now requires a valid non-negative integer age that
is not explicitly marked unknown before selecting between the two revival
items. The special fly/leave/guest branch still selects suffix 0 without an age
comparison, matching the recovered native branch order. Missing or explicitly
unknown age now shows the unresolved-state panel and leaves both pill stocks
and the master's life state unchanged.

## Verification

- Focused UI tests for local revival, replacement, special-state prompt
  selection, queued special-state prompts, and missing/unknown-age handling
  pass 4/4.
- Focused game tests for longevity-pill revival, event 147 relationship
  history, and unknown account inventory pass 3/3.
- The current full game-state test file passes 443/443.
- Static source evidence remains in `native-sect-master-death-analysis.json`.

## Remaining limits

The 九轉還魂丹 route stops at `root.useitemv` and its external
`useitemv.php` service. Successful server responses, receipt/transaction
behavior, and the resulting native state writes are not established, so the
prototype intentionally does not consume that item or revive the master on
that route. Controlled original-app interaction and visual parity also remain
unverified.
