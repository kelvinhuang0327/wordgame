# `leavec` relationship checklive known-prefix handling

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned `person.leavec(-1)` path visits partner, master, parents, children, apprentices, and refriends in that order. The relationship scan uses a temporary deduplication list; the recorded effects and relation codes are in `research/evidence/native-guest-departure-analysis.json`. A child, apprentice, or reciprocal friend is checked for live eligibility before `relaleave` applies its feel and event-68 effects.

## Repair

`applyNativeGuestCaptureRelationshipEffects` now uses the ordered `nativeCheckLiveWithKnownPrefix` result for children, apprentices, and refriends. It retains relation effects already applied, returns the first unresolved person and lifecycle field, and stops later relationship writes. Event 67 also withholds its guest-event follow-up when the `leavec` scan stops at an unknown checklive gate. Event 143 surfaces the unresolved relation gate in its effect summary; event 64 exposes the helper result directly.

## Verification and limits

- `test/native-event67-expiry.test.mjs`: the new known-prefix regression passes; a full focused file run is recorded in the current validation summary.
- Static relationship order and event-64 `person.leavec(-1)` call are hash-pinned in `native-guest-departure-analysis.json` and `native-guest-departure-disassembly.txt`.
- The master probability draw, checkprot injury fallout, complete Unity RNG phase, event-143 opaque name value, save acceptance, and controlled original-app behavior remain unresolved. Social-relations and expulsion rows remain partial.
