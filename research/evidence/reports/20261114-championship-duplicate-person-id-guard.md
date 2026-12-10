# Championship duplicate-person ID guard

Date: 2026-11-14 (Asia/Taipei)

## Finding

Build 1.368 stores persons in an ID-keyed `Dictionary<Int32, person>` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs`). Championship candidate creation allocates into that person namespace; master enumeration and selection/decision callbacks also resolve people by ID. A duplicate local roster ID could produce an unreliable candidate ID, show duplicate/ambiguous masters, or send a callback to the first matching object.

## Repair

- Candidate generation and master enumeration now stop when any current person ID is duplicated, invalid, or outside the native nonnegative Int32 range.
- Master selection and championship decision callbacks apply the same roster identity guard before lookup or mutation.
- The rejection is explicit (`unknown-person-roster` / `unknown-master-roster`) and does not consume RNG or alter equipment, prompts, or candidate state.

## Verification and limits

- Added regressions for duplicate-roster candidate generation/master enumeration and for ambiguous pending candidate callbacks.
- Duplicate-ID focused tests pass 2/2 selected (539 filtered). The championship-focused test group passes 10/10 (531 filtered), including normal candidate creation and selection.
- This addresses only local ID ambiguity. Native behavior for corrupt duplicate-ID saves and original-app tournament outcomes remain unverified.
