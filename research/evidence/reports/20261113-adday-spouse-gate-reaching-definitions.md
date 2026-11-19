# `person.adday` spouse-gate reaching definitions

Date: 2026-11-13 (Asia/Taipei)

## Finding

The pinned `person.adday` method compares the event-142 `Random.value` sample
against D11 at `0x00B1EF20`, then compares the event-145 sample against D10 at
`0x00B1F1CC`. The local literal loads are D11 = 1/360 at `0x00B0DDE8` and D10
= 1/3600 at `0x00B0DDE0`. Neither load dominates its comparison in the
instruction-level control-flow graph:

| Gate | Compare | Reaching definitions |
| --- | --- | --- |
| Event 142 | `0x00B1EF20 FCMP D0, D11` | `METHOD_ENTRY`, `0x00B0DDE8` |
| Event 145 | `0x00B1F1CC FCMP D0, D10` | `METHOD_ENTRY`, `0x00B0DDE0` |

The graph includes the recovered 146-entry adday type switch. A reachable path
to the event-142 comparison bypasses the D11 load. The two managed call sites
are in `root.ctoday` at `0x00BCEBD0` and `0x00BCEE24`; the traced `root.ctoday`
and `root.mainloop0` bodies do not define D10 or D11. They therefore do not
resolve either method-entry reaching value. The local thresholds cannot safely
be applied as global event probabilities.

## Prototype correction

`advanceNativeAddaySpouseRelationshipEvents` now consumes and validates the
event-142 sample, then stops before any gift, relationship, history, or later
RNG effects when the known pair and equipment state permit a gift. If the pair
or equipment preflight is incomplete, it also stops at that boundary. When
the state proves event 142 cannot have an observable effect, it consumes and
validates the event-145 sample. It stops before a possible proposal or its
event-143/144 outcome; a proven ineligible pair or a known non-mutual friend
can safely return without those effects.

This is a fail-closed boundary, not an event implementation or a claim of
native trigger parity. The event-142/145 downstream effects remain unverified
until their reaching values or controlled native outputs are available.

## Evidence

- `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt` SHA-256:
  `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`.
- `root.txt` SHA-256:
  `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`.
- The exact local threshold loads and compare sites are present in the pinned
  instruction listing. The reaching-definition trace retains `METHOD_ENTRY`
  for both compare points.
- The native app/build 1.368 was unavailable; no native app was launched.

## Verification and limits

- Focused spouse-gate and shared-RNG tests: PASS, 7 passed, 0 failed (494
  unrelated game tests skipped).
- Related adday/RNG-order and family-7 routing tests: PASS, 4 passed, 0 failed
  (497 unrelated game tests skipped).
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: PASS.
- Full suite and controlled build 1.368 replay were not run.
