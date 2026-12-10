# Unresolved spouse adday gate: shared RNG stop

Date: 2026-11-13

## Finding

`advanceNativeAddaySpouseRelationshipEvents` can return
`unknown-native-adday-spouse-event` after consuming an invalid event-142 or
event-145 gate sample. Before this change, `advanceSeason` recorded the
unknown result and immediately continued to the next roster entry, allowing
later people to consume the same injected RNG stream after its continuation
became unresolved.

## Change

`advanceSeason` now records `nativeAddayRngOrderStop` with call site
`adday-spouse-relationship` when this branch returns an unresolved spouse
result. It skips the remaining same-person callback and later non-pet roster
entries; the existing post-stop path retains its native money fallback
accounting. A fully resolved spouse result continues through the existing
mapped handling.

## Focused verification

- `node --test --test-reporter=tap --test-name-pattern='advanceSeason stops later roster draws after an unresolved spouse adday gate' test/game.test.mjs` — PASS, one selected integration test, 0 failures. Its two fresh-state cases inject invalid samples at the event-142 and event-145 gates and assert the recorded consumed prefix, skipped roster IDs, and no later RNG draws.
- `node --check src/game.mjs` and `node --check test/game.test.mjs` — PASS.
- `git diff --check` — PASS.

This covers the local shared-stream boundary for these two invalid-gate cases.
Unity RNG parity, other unresolved adday call sites, and controlled build
1.368 behavior remain open; the social-relations and auto-recruitment matrix
rows remain partial.
