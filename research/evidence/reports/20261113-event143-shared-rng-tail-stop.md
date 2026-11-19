# Event 143 unresolved RNG tail: shared stream stop

Date: 2026-11-13 (Asia/Taipei)

## Finding

The mapped event-119 continuation can apply the known event-143 replacement-spouse effects and still return a partial result when its guest, leave, or relationship tail has unresolved RNG order. `advanceSeason` recorded that result but continued to later roster entries, allowing them to draw from a shifted stream.

The event-143 partial result also carries an unrelated unresolved event-83 W22 runtime value. That value alone does not make RNG ordering unknown and must not stop later callbacks.

## Repair

`advanceSeason` now stops the shared adday stream after an event-143 partial only when `unresolvedEffects` contains a specific RNG-order or unknown-master-RNG marker:

- `guestevent-enemy-list-rng-order`
- `leaveevent-apprentice-gate-rng-order`
- `leavec-master-rng-order`
- `leavec-master-relationship-rng-unknown`

The stop retains the completed event-143 prefix, marks the remaining non-pet roster entries as skipped, and leaves W22-only partial results on their known continuation path.

## Focused verification

- Event-143 shared-stream integration regression: PASS. An invalid draw at the first unresolved guest-event tail records the stop and prevents any later roster draw.
- W22-only integration regression: PASS. When event 143 reports only `event-83-W22-runtime-low-word-ASLR-value`, no RNG stop is recorded and later roster draws continue.
- Existing direct event-143 producer test: PASS.
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: PASS.

The hash-pinned event-143/144 writer analysis supports the mapped callback/history path. Controlled build 1.368 replay remains unavailable; this repair establishes the local fail-closed boundary, not original-app RNG parity.
