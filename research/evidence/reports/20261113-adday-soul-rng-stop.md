# Soul progression unresolved RNG boundary

Date: 2026-11-13

## Scope

The pinned `person.adday` order places fifth-slot soul progression before event 59 and the automatic-recruitment route. A threshold awakening can consume a selector and soul-face payload draws.

## Finding and change

`advanceSeason` previously recorded an `unknown-rng` soul-face result but still continued into event 59 and the later recruitment gates for the same person. Because those routes share Unity's process-wide RNG, the values after the invalid selector or payload sample were not a trustworthy continuation.

`src/game.mjs` now records `equipment-soul-progression` as the unresolved shared-RNG stop and continues the roster loop immediately. The known threshold crossing and `soulb` mutation remain applied; later non-pet roster entries are skipped by the existing stop guard. The result exposes the known number of samples reached before the failure.

## Focused verification

- `node --test --test-name-pattern='advanceSeason stops later adday RNG after an invalid soul-face selector|advanceSeason spends soul-awakening RNG before automatic-recruitment gates' test/game.test.mjs` — PASS 2 selected tests, 0 failures. One regression verifies the valid seven-draw awakening precedes recruitment; the other injects an invalid selector after two known prior samples and verifies that subsequent adday RNG is not consumed.
- `node --check src/game.mjs test/game.test.mjs` — PASS.
- `git diff --check` — PASS.

This is a conservative model boundary, not evidence that Unity itself stops processing. Full-suite testing, original-app RNG parity, and controlled build 1.368 replay were not run. The 27-row matrix notes the shared mechanism under rows 1, 7, and 19; their statuses remain partial/mapped.
