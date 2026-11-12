# Native wedding refriend RNG validation

Date: 2026-11-06

## Finding

The modeled `person.wedding()` history tail emits events 157, 158, or 159 while scanning `refriends`. Its event-157 guest gate and event-159 non-guest gate each use a native `Random.value < 0.3` comparison. The prototype converted each raw injected draw with `Number(...)` and checked only finiteness, so a coercible string or a finite value outside `[0, 1]` could create an unsupported history result.

## Change

- Both RNG branches now use `readNativeUnityRandomSample`, validating the original numeric sample and Unity bounds before float32 conversion.
- Invalid guest samples return a partial wedding-tail result tagged `guest-refriend-event157`; invalid non-guest samples use `non-guest-refriend-event159`.
- The primary marriage callback remains applied, while no event-157/158/159 personal or sect history is invented after a malformed draw.

## Verification

- `node --test --test-reporter=spec --test-name-pattern='event 145 wedding rejects malformed refriend RNG|event 145 wedding transfers|event 145 acceptance forms' test/game.test.mjs`: 3 passed, 0 failed, 403 skipped.
- The regression checks malformed string, null, boolean, below-zero, and above-one samples on both the guest and non-guest branches, including draw count, stage, preserved event-145 histories, and absence of 157–159 histories.
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: passed.
- The native behavior is sourced from the pinned ARM64/Cpp2IL `person.wedding()` slice documented in `research/evidence/native-person-wedding-family-tail-20261030.md`.

## Remaining limits

This closes malformed input handling for the modeled event-157 and event-159 chance boundaries. The native global RNG state/call order, other incomplete wedding effects and records, and controlled original-app callback output remain unresolved. The full project suite was not rerun.
