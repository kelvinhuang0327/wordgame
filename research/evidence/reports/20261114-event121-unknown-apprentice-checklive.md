# Event 121 unknown apprentice checklive boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned `person.adday` analysis requires `person.apprenticescount()` to report at least one live apprentice before the event-121 friend/apprentice match. The event-121 result applies feel -10 and personal and sect history, then returns before later pet gates and guest creation. The mapped no-partner gate already required independently known apprentice and friend lists, but it counted apprentices through boolean `nativeCheckLive`; an unknown lifecycle flag therefore looked like an ineligible apprentice and could be mistaken for a complete no-match.

## Repair

`resolveNativeAddayNoPartnerEvent121` now evaluates each apprentice with `nativeCheckLiveWithKnownPrefix`. A known non-live apprentice is skipped. An unknown lifecycle field returns an unresolved eligibility record and stops the ordered scan before deciding whether event 121 triggered. A known flying apprentice still receives the native `set_live(false)` prefix side effect before the later unknown candidate is reached. The caller stops the no-partner route before event effects or RNG when the precheck is unresolved.

## Verification and limits

- `test/native-adday-no-partner-event121.test.mjs`: 5 passed, 0 failed. The new regression verifies the unknown `fly` field, preserved known flying-prefix side effect, no event history/feel mutation, and zero RNG draws.
- `test/game.test.mjs` no-partner precheck selection: 1 passed, 0 failed; later shared RNG work remains stopped.
- `node --check src/game.mjs`, `node --check test/native-adday-no-partner-event121.test.mjs`, and `git diff --check`: PASS.
- Full suite and controlled original-app replay were not run; the original app is unavailable.

This repairs local event-121 known-prefix handling only. Complete adday ordering, candidate/reference completeness, Unity RNG/runtime parity, and original-app output remain open; matrix rows 3 and 13 stay `PARTIAL_MODELED`.
