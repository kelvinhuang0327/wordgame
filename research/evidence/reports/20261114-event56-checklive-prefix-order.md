# Event 56 selected-target `root.checklive` prefix ordering

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned event-56 handler resolves the selected enemy, calls
`root.checklive`, and then reads the target level. A failed live or level gate
enters the shared guest-event expiry tail. The selected enemy lookup still
comes first, so a native missing-key exception remains before both checks.

The shared `root.checklive` field order is separately pinned by the event-55
candidate analysis against the same-build `root.txt`: `_fly`, `ispet`, `_live`,
`_leave`, `onevent`, then `_guest`. A flying person first receives
`person.set_live(false)` and is rejected. These findings justify preserving
the known prefix and stopping at the first unknown field.

## Repair

`advanceNativeGuestEvent56Expiry()` now uses the status-aware
`nativeCheckLiveWithKnownPrefix()` result before reading either level:

- A known ineligible selected enemy takes the native shared follow-up even if
  its level is missing.
- An unknown `root.checklive` field returns unresolved at that field and does
  not read the later level gate.
- An eligible enemy proceeds to the target and source level checks in order.

Two regressions cover a known pet rejected before its missing level and an
unknown `ispet` field stopping before that level read. Both retain the selected
enemy RNG draw and avoid history or injury effects on the unresolved path.

## Evidence and verification

- `npm run analyze:guest-event56-expiry` passes with
  `PASS_HASH_PINNED_EVENT56_STATIC_EXPIRY_EFFECTS`.
- Event-56 static evidence records target resolution as dictionary lookup,
  `root.checklive`, then level gate; the related event-55 analysis pins the
  shared `root.checklive` field order.
- Event-56 focused game tests pass, including the two new prefix-order
  regressions.
- Combined event-55/56, guest-expiry, leave-event, recruitment, and adday
  regression suite passes **608/608**.
- `node --check` for the changed source and test, plus scoped `git diff --check`,
  pass.
- No controlled build-1.368 runtime replay was performed.

## Remaining scope

This repairs local branch and knownness order only. Unity global RNG state,
per-save dictionary ordering after arbitrary mutation, event-137/172 native
history behavior, controlled build-1.368 input/output, save acceptance, and
rendered history parity remain unresolved. Matrix row 22 stays
`PARTIAL_MODELED`.
