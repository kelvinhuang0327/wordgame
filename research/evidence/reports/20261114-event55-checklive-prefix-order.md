# Event 55 candidate scan and root.checklive prefix order

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned `person.adday` event-55 candidate search checks, in order:
`root.checklive`, source `refriends`, opposite-sex `get_sex`, then source
`friends`. The pinned `root.checklive` body reads `_fly`, `ispet`, `_live`,
`_leave`, `onevent`, and `_guest` in that order. A flying person is first
passed to `person.set_live(false)` and then rejected.

The prototype previously prechecked every candidate lifecycle flag before
calling `root.checklive`, and required both source relation lists before
scanning. This could stop on a later unknown field before applying the known
flying-person side effect, report an unknown list that the native branch would
not yet read, or skip `ispet`'s native precedence over `_live`.

## Repair

- `nativeCheckLiveWithKnownPrefix()` now reads `ispet` before `_live`, matching
  the hash-pinned field sequence after the flying check.
- Event 55 now uses the status-aware live check directly, preserving the
  `set_live(false)` prefix and stopping at the first actually read unknown
  field.
- Event 55 reads `refriends` only after a candidate passes `root.checklive`,
  and reads `friends` only after the opposite-sex gate.

## Evidence and verification

- `scripts/analyze_native_guest_event55_expiry.py` now hash-pins both
  `person.txt` and `root.txt` and verifies the candidate filter order plus
  `root.checklive` field-order instruction anchors.
- The analyzer passes with status
  `PASS_HASH_PINNED_EVENT55_FRIEND_AND_PERSONS0_CANDIDATE_SEARCH`.
- Regressions cover a flying candidate with later lifecycle fields absent,
  deferred `refriends` access, and `ispet` being read before a known-dead
  `_live` field.
- The affected game, recruitment, leave-event, guest-event-65/67, and adday
  fallback test files pass together: **606/606**.
- JavaScript/Python syntax and scoped diff checks pass.

## Remaining scope

This corrects local access order only. Per-save `dns.persons0` dictionary
ordering after arbitrary mutation, Unity global RNG parity, controlled
build-1.368 output, and rendered history comparison remain unresolved. Matrix
row 21 remains `PARTIAL_MODELED`.
