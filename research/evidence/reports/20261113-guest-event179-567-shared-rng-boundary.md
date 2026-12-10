# Guest events 179 and 567 shared RNG boundary

Date: 2026-11-13

## Finding

The event-179 expiry path can return after an unresolved fallin, gift-level, or equipment-generation prefix, and the event-567 path can apply its known effects before returning an unresolved `root.guestevent` follow-up. `advanceSeason` recorded those outcomes but did not stop later people from using the same injected RNG stream.

## Change

`advanceSeason` now stops shared-RNG roster processing when event 179 has an unresolved relationship/gift prefix, an unresolved follow-up, or a known guest-level/reward-creation gap that can change RNG order. Event 567 now stops when its `root.guestevent` follow-up is unresolved. Known event effects and history writes already completed by the handler remain in place.

The stop is a conservative prototype boundary; it does not claim that the original app halts processing. Normal event-567 scheduling with known inputs still proceeds, including the mapped event-179 gate and timer.

## Focused verification

- `node --test --test-name-pattern='event 179 stops gift history and follow-up|event 567 counts down, resolves creator state, applies feel|event 567 stops later shared-RNG roster entries|event 567 schedules event 179' test/game.test.mjs` — PASS 4 selected tests, 0 failures. This covers event-179 RNG/input prefixes, event-567 unresolved follow-up stopping, and the known event-567 scheduling route.
- `node --check src/game.mjs test/game.test.mjs` — PASS.
- `git diff --check` — PASS.

No full suite or controlled build 1.368 replay was run. Unity RNG state and original-app output remain unverified. The 27-row matrix notes the shared boundary on rows 1, 7, 13, and 19; none of those rows is closed.
