# Deterministic cday money after an event-78 RNG stop

Date: 2026-11-13

## Finding

`root.ctoday` processes each person’s `cday` immediately before that person’s
`adday`. An unresolved event-78 proposal branch stops the shared adday RNG
stream for later roster entries. The hash-pinned event-78 paths modeled here
write relationship, proposal, and history state; they do not write
`root.floats`. Therefore the later person’s deterministic cday money check can
still use the current known money balance without resuming any RNG-dependent
callback.

Pinned inputs: `research/evidence/native-ctoday-money-maintenance-analysis.json`
maps the cday fee table and ledger branch; the event-78 dispatcher evidence is
in `research/evidence/reports/20261023-relationship-event-78-79-analysis.md`.

## Change

When the shared-stream stop is specifically `event78-relationship-proposal`,
`advanceSeason` applies later eligible persons’ cday money maintenance, then
skips their RNG-dependent cday high-realm path and all adday callbacks. The
skip record exposes the cday money status separately. Other unresolved
call-sites continue to skip later roster entries before cday because their
prior state effects have not been established as money-neutral.

## Verification

- Focused cday money, UI pricing, spouse/event-78, event-57, and event-59
  shared-RNG-stop regressions pass with a `node --test` name-pattern selection
  across `test/game.test.mjs` and `test/ui.test.mjs`.
- `node --check src/game.mjs` and `node --check test/game.test.mjs` pass.
- `git diff --check -- src/game.mjs test/game.test.mjs` passes.
- Full suite and controlled build 1.368 replay were not run.

This closes only the local regression where an unresolved event-78 prefix
prevented a later person’s deterministic cday money check. Economy row 10 and
relationship rows remain `PARTIAL_MODELED`; native save/reload and runtime
parity remain unverified.
