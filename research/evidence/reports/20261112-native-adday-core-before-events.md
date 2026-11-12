# Native adday core progression before later event routes

Date: 2026-11-12 (Asia/Taipei)

## Finding

The static `person.addday` disassembly places its experience update and
automatic `canlvup` attempt at `0x00B0D800`, followed by the annual age counter
and lifespan/force-recovery branches at `0x00B0D824`–`0x00B0D904`. Those are
the per-person tick effects; later event routes can return before the prototype
reached the old shared tail. The old placement therefore skipped experience,
age-counter, and recovery processing for a person when a later route returned
early. For local-only saves, this also suppressed the estimated experience
gain. The age-unknown event-81 fixture exposed a missing recovery disclosure.

The evidence is static disassembly, not a controlled original-app replay. The
model keeps all imported unknown values unresolved and does not claim overall
native parity.

## Change

- Move the cday-derived native experience application, local-only fallback,
  automatic breakthrough branch, annual age update, and low-force recovery
  ahead of later adday relationship and guest routes.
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
  an explicit RNG prefix reach those intended downstream history branches.
- Keep Rows 3 and 6 `PARTIAL_MODELED`; Unity stream parity, complete native
  input provenance, and controlled original-app behavior remain unverified.

## Verification

- Focused experience, age/recovery, and automatic-breakthrough selection:
  13 passed, 0 failed (575 unrelated cases filtered across the two test files).
- Event-81 producer, auto-recruitment, and adday-fallback suites: 43/43 passed.
- `node --check src/game.mjs` and `node --check test/game.test.mjs` passed.
- The earlier broad `test/game.test.mjs` run (406/456 passed, 50 failed) predates
  this ordering change. It had no clean pre-change baseline and is not a
  current-tree result. The full game suite was not rerun for this increment.
- No controlled original-app replay was performed.

## Current source hashes

- `src/game.mjs`: `e51e38413af9136fc3a672a150ee29bf93101bb7d09a2df9738e0f8c6ce064f7`
- `src/main.mjs`: `d51ca703b84911fc458490a0b66ca9b6aad5b93a14ed24149501e718aacaf0ac`
- `test/game.test.mjs`: `8943b62412248d7108dec90f3f2a921d8566ce5256a24de1f256ee0402e502f6`
- `test/ui.test.mjs`: `b208aeada565ab097d74f15a5a37ea02c04c653a9a7a1a4de508147cbe02a9aa`

## Evidence hashes

- `research/evidence/native-daily-recovery-disassembly.txt`:
  `0b5d592aec870cb0a63822c72942312aad89e8209199cd2f5cd1578fed0337a39`
- `research/evidence/native-event81-113-prompt-analysis.json`:
  `d9d592aec870cb0a63822c72942312aad84c17b385ca3d21e5e752a012080f90`
