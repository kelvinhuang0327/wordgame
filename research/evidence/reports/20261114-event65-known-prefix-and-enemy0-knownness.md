# Event 65 fallback `root.checklive` prefix and enemy0 knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned event-65 analysis orders the persons0 fallback gates as candidate
job lookup, `root.checklive`, level, source enemy-list membership, job filter,
tag threshold, and acceptance RNG. Its family-seven sex-mismatch branch tests
source `enemy0` only when the source has no friends; the other-family branch
tests the selected candidate's `enemy0` only after its friend list is empty.
Both comparisons require the native value to equal `-1` before calling
`setfriends`.

The shared same-build `root.checklive` field sequence is separately pinned by
the event-55 candidate analysis: `_fly`, `ispet`, `_live`, `_leave`, `onevent`,
then `_guest`; a flying person receives `set_live(false)` before rejection.
Previously event 65 prechecked all six projected flags in a different order,
and both `enemy0` branches trusted an integer placeholder without checking its
explicit knownness marker.

## Repair

- The persons0 fallback now calls `nativeCheckLiveWithKnownPrefix()` after the
  native job gate. It skips known ineligible candidates, preserves the flying
  side effect, and returns unresolved at the first field the native path would
  read if that field is unknown.
- The family-seven source and other-family candidate branches now use
  `hasKnownNativeEnemy0()` before interpreting `-1`. Explicitly unknown
  placeholders stop before relationship mutation or history writes.

Five regressions cover a known pet with a later unknown leave field, both
unknown-enemy0 mismatch branches, unknown source enemy0 during the initial
clearfriends prefix, and duplicate local source IDs before any event-65 effect.

## Evidence and verification

- `research/evidence/native-guest-event65-expiry-analysis.json` pins the
  fallback gate order and the two enemy0 conditions; the event-55 static
  analysis pins the shared `root.checklive` field order.
- The event-65 focused file passes **19/19**, including the five added boundary
  regressions.
- Combined affected event-55/56/58/60/65, guest-expiry, leave-event,
  recruitment, and adday regression tests pass **619/619**.
- `node --check` for changed source and tests, plus scoped `git diff --check`,
  pass.
- No controlled build-1.368 runtime replay was performed.

## Remaining scope

This corrects local candidate gating and unknown-value handling. Dictionary
order after arbitrary mutation, Unity global RNG state, unmodeled event-65
branches, and controlled original-app output/history comparison remain open.
Matrix row 27 remains `PARTIAL_MODELED`.
