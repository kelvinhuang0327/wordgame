# Event 57 duplicate local person-ID boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned event-57 expiry tail resolves its person by ID before calling
`root.guestevent`. The native `dns.persons` structure is a dictionary keyed by
person ID, so one key identifies one person. The prototype roster is an array;
if it contains duplicate IDs, `getDisciple()` alone can silently select the
first row and proceed with an ambiguous projection.

A regression reproduced this before the repair: an event-57 person with a
duplicate local ID reached the non-seven scheduler and was reported applied.

## Repair

`advanceNativeGuestEvent57Expiry()` now requires an array roster with exactly
one matching ID and verifies that `getDisciple()` returns the expiring record.
An ambiguous identity remains unresolved before family-based scheduling or any
RNG draw.

## Evidence and verification

- `research/evidence/native-guest-event57-expiry-disassembly.txt` pins the
  event-57 shared tail, person-ID resolution, and `root.guestevent` call.
- The duplicate-ID regression fails on the old behavior and passes after the
  guard; all four event-57 focused tests pass **4/4**.
- The event-65 focused file also passes **19/19** after applying the same
  unique-source-ID guard.
- The combined affected guest-expiry, leave-event, recruitment, and adday suite
  passes **619/619**.
- Source/test syntax and scoped diff checks pass.
- No controlled build-1.368 runtime replay was performed.

## Remaining scope

The guard prevents an ambiguous local array from standing in for the native
dictionary. It does not establish Unity RNG parity, save acceptance for
malformed duplicate rows, timer behavior in the original app, or rendered
output parity. Matrix row 24 remains `PARTIAL_MODELED`.
