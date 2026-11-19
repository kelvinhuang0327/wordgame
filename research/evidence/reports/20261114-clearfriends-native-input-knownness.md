# `person.clearfriends` native field knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The same-build `person.clearfriends` path checks `partner0` first, then the
stored `_live` value, self/same-sex, source `enemy0` with candidate family 7,
source father and mother IDs, and source children membership. Event-55 and
event-65 handlers call this helper before their own candidate-selection paths.

The prototype already stopped when values were malformed, but several numeric
or boolean placeholders could still be treated as known even when their
per-field markers explicitly said unknown. That could remove a friend or
continue selection using an unverified `_live`, `enemy0`, parent, or children
value.

## Repair

`clearNativeFriendsInNativeOrder()` now checks each field at its mapped read
boundary:

- `_live` uses `nativePersonLifecycleFlag()` so an explicit unknown marker
  cannot remove a friend based on a placeholder boolean.
- `enemy0`, father, and mother use their relationship knownness markers.
- `childrenIds` uses the shared native-list knownness check.

If a needed field is unknown, cleanup stops at that entry, preserves prior
removals, keeps the unresolved friend in place, and does not start event
selection. Existing `partner0` knownness and missing-key prefix behavior remain
in place.

## Evidence and verification

- `research/evidence/native-defense-formation-analysis.json` records the
  `clearfriends` per-entry conditions and `enemy0` field offset; the event-55
  and event-65 records place cleanup before their selection paths.
- New event-55 regressions cover explicit unknown `enemy0`, `_live`, father,
  mother, and children state; the unknown field does not trigger removal or
  selection.
- The event-65 unknown-source-`enemy0` regression covers the same helper from
  the event-65 caller.
- The combined affected guest-expiry, leave-event, recruitment, and adday
  suite passes **617/617**.
- Source/test syntax and scoped diff checks pass.
- No controlled build-1.368 runtime replay was performed.

## Remaining scope

This is local fail-closed input handling based on the pinned helper field
order. It does not prove all imported relationship data, per-save dictionary
behavior after mutation, Unity RNG parity, or controlled original-app results.
Rows 21 and 27 remain `PARTIAL_MODELED`.
