# Event 58 selected-refriend `root.checklive` prefix ordering

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned event-58 handler resolves a selected refriend, checks
reciprocal friendship, age, and the native actor-friends index operand, then
calls `root.checklive` before changing feel or writing history. A known gate
miss enters the shared guest-event tail.

The same-build `root.checklive` field sequence is pinned by the event-55
candidate analysis: `_fly`, `ispet`, `_live`, `_leave`, `onevent`, then
`_guest`. A flying person first receives `person.set_live(false)` and is
rejected. Consequently a known pet must be rejected before a later unknown
leave flag, and a flying target's live-state side effect must survive missing
later fields.

## Repair

`advanceNativeGuestEvent58Expiry()` now uses
`nativeCheckLiveWithKnownPrefix()` at the statically mapped gate. It no longer
prechecks all lifecycle booleans in a different order. The helper applies the
known flying-person transition, returns at the first unknown field, or routes a
known ineligible target through the shared follow-up before feel/history.

Two regressions cover a known pet with an unknown later leave flag and a flying
target with an unknown later `ispet` flag. They verify rejection, follow-up,
and the `set_live(false)` side effect without applying feel/history effects.

## Evidence and verification

- `npm run analyze:guest-event58-expiry` passes with
  `PASS_HASH_PINNED_EVENT58_EXPIRY_EFFECTS`.
- The event-58 analyzer pins the handler gates; the event-55 analyzer pins the
  shared `root.checklive` field order from same-build `root.txt`.
- Event-58 focused game tests pass **14/14**, including both new regressions.
- Combined event-55/56/58, guest-expiry, leave-event, recruitment, and adday
  regression suite passes **610/610**.
- `node --check` for the changed source and test, plus scoped
  `git diff --check`, pass.
- No controlled build-1.368 runtime replay was performed.

## Remaining scope

This repairs local field-access and known-prefix ordering only. Unity global
RNG state, per-save dictionary order after arbitrary mutation, controlled
build-1.368 input/output, archive acceptance, and rendered history parity
remain unresolved. Matrix row 23 stays `PARTIAL_MODELED`.
