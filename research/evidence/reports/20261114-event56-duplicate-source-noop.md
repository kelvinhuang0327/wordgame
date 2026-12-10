# Event 56 duplicate-source no-op boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

`advanceNativeGuestEvent56Expiry()` rejected duplicate source IDs, but it first
set `nativeGuestEvent56Resolved = false`. That marker controls the local
expired-event detail text, so a rejected ambiguous call could still change
the displayed resolution state before the identity check. The function also
lacked its own guest/event-56/expired-timer entry gate, so a direct call with a
unique but unrelated person could reach enemy cleanup.

## Repair

The function now confirms the source is the sole roster record for its ID and
passes `guest === true`, `eventNum === 56`, and `eventTime === 0` before
resetting the transient resolution marker. Duplicate/missing identity and
unrelated or non-expired records return unresolved without touching game state
or consuming RNG. For a valid event-56 guest, the marker is still reset before
validating the enemy list, so unresolved valid-source events remain visible as
unresolved.

## Verification

- Regressions cover a previously resolved marker with duplicate source ID and
  non-expired/unrelated entry states; each deep-compares the game and verifies
  zero RNG draws.
- `node --test --test-name-pattern='event 56' test/game.test.mjs`: 24 passed,
  520 unrelated tests filtered.
- `npm test`: 1,301/1,301 passed; `node --check src/game.mjs
  test/game.test.mjs` and `git diff --check` passed.
- Controlled build-1.368 event-56 replay remains unavailable.
- Matrix row 22 remains `PARTIAL_MODELED`.
