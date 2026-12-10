# Guest expiry paths now use the full root.guestevent scheduler

Date: 2026-11-12 (Asia/Taipei)

## Finding

Several modeled expiry handlers called `root.guestevent` through a helper that returned a no-op for every family except 7. The pinned `root.guestevent(person)` body has a second branch for all other families: it checks `flags.Contains(30)` and `root.checklive(person.par0)`, schedules event 179 when `Random.value < 0.5`, and otherwise falls through to the non-seven selector. The event-56 and event-58 analyzers explicitly identify their handlers' shared `root.guestevent` tails; event 61's no-candidate path and the event-62 branches also use that common method after their scans.

## Repair

`scheduleNativeGuestExpiryFollowup` now delegates to the existing complete `scheduleNativeAddayGuestFollowup` model. Its non-seven path preserves the native order: known flag/par0 eligibility, strict event-179 gate and delay, then the ordinary selector and delay when the gate is not taken. Missing flags and other unknown scheduling inputs remain unresolved. This updates the event 56, 58, 61, 62 and modeled event-67 follow-up sites; event 57 and event 66 already use the same full scheduler.

Regression fixtures now mark the empty native flag list as known where the tests need a resolved non-seven selector path. The event 56 and 58 tests account for the selector/delay draws after their event-specific effects.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/root.txt`, SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`: hash-pinned `root.guestevent` family split, flag-30/par0 gates, strict `.5` comparison, event-179 assignment, and selector fallback.
- `research/evidence/native-guest-event56-expiry-analysis.json`, SHA-256 `bbebeed106508d9044cc7cffccd6976b38bd7b61a046e527360139c6c0082f5f`: identifies the event-56 rescued/injured shared tail to `root.guestevent`.
- `research/evidence/native-guest-event58-expiry-analysis.json`, SHA-256 `85e595b21126fd5e36936f3cbab232f83336293dac3fee544734bdf4f3047d8e`: pins the event-58 shared tail at `0x00B11A8C`.
- `research/evidence/reports/20261112-event61-enemy-pass-prefix.md` and `research/evidence/reports/20261112-event62-checklive-prefix.md`: document their event-specific prefixes and known unresolved suffixes.
- `research/evidence/reports/20261112-event57-generic-root-guestevent.md` and `research/evidence/reports/20261112-event66-no-candidate-expiry.md`: document the event-57 and event-66 entry points to the same scheduler.

## Verification and limits

- Focused guest expiry tests for events 56, 57, 58, 61, 62, 66 and 67: **39 passed**, 444 unrelated tests filtered from `test/game.test.mjs`.
- Dedicated `test/native-event67-expiry.test.mjs`: **5 passed**.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, `node --check test/native-event67-expiry.test.mjs`, and `git diff --check`: **PASS**.
- The native app is unavailable. Unity global RNG parity, complete event-67 caller/tail evidence, controlled original-app output, and full gameplay equivalence remain unverified; the affected replica-matrix rows remain partial.
