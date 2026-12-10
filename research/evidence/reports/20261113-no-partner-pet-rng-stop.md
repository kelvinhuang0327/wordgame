# Unresolved no-partner pet route RNG stop

Date: 2026-11-13

## Finding

When a no-partner source reaches `person.adday` but the event-121 apprentice/friend precheck is incomplete, `createNativeAddayPet` returns an unresolved `no-partner-id` route. `advanceSeason` already skipped the later pet/guest segment for that person, but it could still run the later auto-legacy callback and continue processing subsequent people on a stream whose branch continuation was unresolved.

## Change

`advanceSeason` now records `native-adday-pet-no-partner-route` as the shared adday RNG stop. It exits the current person's remaining adday work and the existing roster guard skips later non-pet entries. The known prefix remains applied. The draw count is marked unknown because the unresolved event-121 gate can determine whether the native route returns before later RNG callbacks.

## Focused verification

- `node --test --test-reporter=tap --test-name-pattern='no-partner pet precheck' test/game.test.mjs` — PASS 1 selected test, 0 failures. The test preserves six known earlier draws, then confirms the incomplete event-121 precheck stops same-person legacy work and later roster RNG.
- `node --check src/game.mjs test/game.test.mjs` — pass.
- `git diff --check` — pass.

No full-suite run or controlled build 1.368 replay was performed. This is a conservative local boundary and does not establish native continuation semantics or Unity RNG parity.
