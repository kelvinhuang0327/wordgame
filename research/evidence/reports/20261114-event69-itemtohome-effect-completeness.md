# Event 69 itemtohome effect-refresh completeness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned `person.itemtohome()` callsite inventory confirms that this
helper writes equipment ownership and then calls `person.addequipeff`,
`person.addbookeff`, and `person.addlegacyeff`. The prototype correctly
preserved ownership changes when imported inputs were known, but
`applyNativeItemToHome()` previously returned `complete: true` even when
`refreshNativePersonEffectVectors()` reported `effectsComplete: false`.

A local event-69 probe with an unknown global book collection reproduced the
mismatch: ownership was resolved, the book refresh returned `no-native-books`,
and the event was still reported as fully returned.

## Repair

- `itemToHome.effectsComplete` now reflects the combined effect-refresh
  result. `complete` remains the compatibility flag for equipment-owner
  writes, which are also made explicit as `ownershipComplete`.
- An event-69 expiry with unknown book inputs now reports
  `event69-returned-partial`, while retaining the known lifecycle changes and
  personal/sect history writers.

## Verification

- `node --test --test-reporter=spec test/game-event71.test.mjs`: **27/27 pass**,
  including a regression for unknown book inputs and preserved ownership and
  history effects.
- The affected game-model, auto-recruitment callback, and leave-event files
  pass together: **575/575** tests.
- `node --check src/game.mjs` and `node --check test/game-event71.test.mjs`: pass.
- This is a source-model correction against hash-pinned static callsites and
  local state. Controlled build-1.368 replay remains unavailable.

## Remaining scope

Event 69/70/71 still has unresolved Unity RNG parity, imported equipment and
legacy inputs, arbitrary in-session dictionary mutations, generated-person
secondary fields, and controlled original-app output/save acceptance. Matrix
row 20 remains `PARTIAL_MODELED`.
