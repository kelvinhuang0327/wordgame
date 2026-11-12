# Event 55 test fixture provenance correction

Date: 2026-11-11 (Asia/Taipei)

## Finding

The current model intentionally fails closed when `persons0` Dictionary order is not proven. The full test suite exposed one stale `advanceSeason` event-55 fixture that described a dense imported prefix, then created an adday guest, but replaced `nativeImportMetadata` without retaining the post-load creation chronology for that guest. The expected `native-no-candidate` result therefore contradicted the fixture's own missing order proof.

The fixture now records the guest ID in `nativePostLoadCreatedPersonIds`. The gameplay implementation was not changed; unknown-order states still fail closed.

## Verification

- Focused command: `node --test --test-name-pattern='advanceSeason dispatches event 55 with its xun-start persons0 candidate roster' test/game.test.mjs`
- Focused result: 1 passed, 0 failed; 435 skipped by name filter.
- Full command: `npm test`
- Full result: 1040 passed, 0 failed, 0 cancelled, 0 skipped; Node test runner exit code 0.
- `test/game.test.mjs` SHA-256: `2176b6763fed0b1e3c3297ee249b1eb56e59550789e4ef5a1a6b0efc4a0d04e4`

## Limits

This updates prototype regression coverage only. It does not verify controlled original-app event-55 behavior, global Unity RNG parity, non-live imports, or arbitrary in-session Dictionary removals/reinsertions; replica-matrix row 21 remains partial.
