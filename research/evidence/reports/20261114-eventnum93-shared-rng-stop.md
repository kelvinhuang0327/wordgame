# EventNum 93 guest expiry and shared adday RNG boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned `person.adday` instruction-CFG witness in
`native-sect-history-event148-analysis.json` reaches the event-113 predecessor
at `0x00B1C258` with `eventnum=93`, a live guest, `_fly` not set, and
`eventtime=1` before decrement. The witness contains seven direct
`Random.value` calls before `0x00B1C258`. Its branch predicates are locally
consistent, but the analyzer treats conditional edges as feasible and does not
prove the complete route is runtime-reachable.

The prototype previously recorded this unmodeled expiry as
`expiry-effect-unresolved` and continued processing later roster members. That
could reuse the shared Unity RNG stream despite an unresolved adday prefix.

## Repair

When a live, non-flying guest with known age at least 15, `onevent=false`,
`leave=false`, `eventNum=93`, and `eventTime=1` enters the xun, the prototype
keeps the known timer decrement to zero, records the unresolved expiry, and
marks the remaining adday RNG order unknown. Later non-pet roster processing
is skipped under the existing fail-closed policy. The repair does not claim
that the native app stops its xun at this point.

## Verification

- Focused `test/native-event113-scheduler.test.mjs` regression verifies the
  timer decrement, unresolved expiry record, unknown draw count, and skipped
  later resident.
- The current `node --test --test-reporter=spec test/game.test.mjs` run passes
  **526/526** tests. This confirms the local game-model regressions currently
  pass; it does not establish native-app behavior.
- The native CFG evidence remains in
  `research/evidence/native-sect-history-event148-analysis.json`; its route is
  explicitly an over-approximation rather than proof of runtime reachability.

## Limits

The tag-4 D11 reaching definition at `0x00B1C264`, event-113 candidate
eligibility outside the mapped gates, the complete adday flow and RNG order,
and controlled build-1.368 behavior remain unresolved. Matrix row 19 remains
`PARTIAL_MODELED`.
