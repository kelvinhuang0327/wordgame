# Native adday core progression and rare awakening before later event routes

Date: 2026-11-12 (Asia/Taipei)

## Finding

The static `person.addday` disassembly places its experience update and
automatic `canlvup` attempt at `0x00B0D800`, followed by the annual age counter
and lifespan/force-recovery branches at `0x00B0D824`–`0x00B0D904`. The
hash-pinned rare-awakening analysis places its `Random.value` gate at
`0x00B0DEB4`, after recovery and before later adday routes. The native event
29–31 breakthrough-history branch follows at `0x00B0E170`; successful event
branches return to the adday epilogue. The prototype had kept both growth
branches at its old shared tail, so an intervening event route could return
before they ran. The same early return skipped experience, age-counter, and
recovery processing; for local-only saves, it also suppressed the estimated
experience gain. An age-unknown event-81 fixture exposed a missing recovery
disclosure.

The evidence is static disassembly, not a controlled original-app replay. The
model keeps all imported unknown values unresolved and does not claim overall
native parity.

## Change

- Move the cday-derived native experience application, local-only fallback,
  automatic breakthrough branch, annual age update, and low-force recovery
  ahead of later adday relationship and guest routes.
- Move the rare-awakening call to the pinned post-recovery gate and stop the
  shared adday RNG path when its sampled outcome is invalid.
- Move breakthrough-history events 29–31 after rare awakening and before later
  adday routes; successful growth events return before those routes.
- Preserve imported native `exp` when its cday rate is unknown; report the
  unknown before later routes can return.
- Keep the local estimate restricted to saves without native maps and apply it
  before later event-route returns.
- Make the recovery notice identify age and/or trait data as unresolved instead
  of labeling every recovery gap an incomplete trait list.
- Update the malformed automatic-breakthrough RNG regression to place its
  invalid sample at the now-pinned first draw. The test also verifies that an
  unresolved event-81 age gate cannot suppress the annual age-counter update.
- Repair event-29/event-30 integration fixtures so complete source records and
  an explicit RNG prefix reach those intended downstream history branches;
  complete event-78 fixture relationship state before asserting save validity.
- Keep Growth row 4 and Age/recovery row 7 `PARTIAL_MODELED`; Unity stream
  parity, complete native input provenance, and controlled original-app
  behavior remain unverified.

## Verification

- Focused rare-awakening, growth-history, event-29/event-30, and event-78
  integration selection: 10 passed, 0 failed.
- Focused `advanceSeason` and native-xun selection: 25 passed, 0 failed
  (431 unrelated cases filtered).
- Event-81, auto-recruitment, and adday-fallback dedicated suites: 43/43 passed.
- Focused UI disclosures for unknown experience, recovery age, and shared-RNG
  stops: 3/3 passed.
- `node --check` passed for `src/game.mjs`, `src/main.mjs`, `test/game.test.mjs`,
  `test/native-autorecruitment.test.mjs`, and `test/ui.test.mjs`.
- The earlier broad `test/game.test.mjs` run (406/456 passed, 50 failed) predates
  this ordering change. It had no clean pre-change baseline and is not a
  current-tree result. The full game suite was not rerun for this increment.
- No controlled original-app replay was performed.

## Follow-up verification (2026-11-12)

- Repaired integration fixtures so the B20144 creator tests reach the intended
  branch after the known leave-event return; malformed creator RNG still fails
  closed before later relationship callbacks.
- Marked the event-142/143/144/145 and event-179 fixture relationship fields as
  complete where the save validator requires explicit native provenance.
- Aligned the event-179 boundary sample with the observed six-draw prelude and
  the following equipment-level roll.
- Focused game regressions for B20144, events 142–145, 143, 179, 36, 56–60,
  and 57 passed. The native save-import/auto-recruitment modules, event-71,
  event-65, history-display, UI, backend-boundary, time-loop, secret-realm,
  and work-page focused suites also passed.
- `node --check` for `src/game.mjs` and `test/game.test.mjs`, plus
  `git diff --check`, passed. The full suite and controlled original-app replay
  were not run.

## Current source hashes

- `src/game.mjs`: `d5b9fc10d2c4b7e4b2a7c3e8ce9d9e662919bc75d2ec6583c4a89aa360bcc470`
- `src/main.mjs`: `d51ca703b84911fc458490a0b66ca9b6aad5b93a14ed24149501e718aacaf0ac`
- `test/game.test.mjs`: `78fc10d1250dd9934d94666cbddd861adbfe9dcb0d9b131a2ecf3f8f3c4080aa`
- `test/native-autorecruitment.test.mjs`: `770605e06a4520830902e41748d87e87f18c311e85bf78c2381a2b0f9cc3d3d2`
- `test/ui.test.mjs`: `da59d49c4d22801a0b4156c654f61fe1efb8e2ac9f18fa16736ed23a0219f55b`

## Evidence hashes

- `research/evidence/native-daily-recovery-disassembly.txt`:
  `0b5dc28db101c6a47f217967110d001fa89e8209199cd2f5cd1578fed0337a39`
- `research/evidence/native-event81-113-prompt-analysis.json`:
  `d9d592aec870cb0a63822c72942312aad84c17b385ca3d21e5e752a012080f90`
- `research/evidence/native-rare-awakening-analysis.json`:
  `4f5df4ac98e7c18c7b586aaa2737d729072fedc52a020831276592dd6f89d4f1`
- `research/evidence/native-legacy-creation-analysis.json`:
  `a26d63e1dd350d36e75b62f501d9b19f13d8ae72b6d5f342b6ebadc253f7c19b`
