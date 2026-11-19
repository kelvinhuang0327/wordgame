# Native event 51 duplicate caller ID guard

Date: 2026-11-14 (Asia/Taipei)

## Finding

Build 1.368 stores `dns.persons` as `Dictionary<Int32, person>` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/dns.cs`). The local auto-recruitment handler receives one caller object but keeps people in an array. If that array has duplicate caller IDs, the handler could consume shared RNG and create an offer for an ambiguous row that cannot map to one native dictionary entry.

## Repair

`createNativeAutoRecruitment` now requires exactly one roster record with the caller ID and requires that record to be the supplied caller object. Otherwise it reports `unknown-caller-identity` before capturing queues, reading capacity, consuming RNG, or generating equipment/people.

## Verification and limits

- Added a duplicate-caller regression that verifies zero RNG draws, no equipment creation, and no pending prompt.
- `node --test --test-reporter=spec test/native-autorecruitment.test.mjs`: 23 passed, 0 failed.
- This is a local identity-boundary guard. It does not establish native handling of corrupted duplicate serialized person rows or controlled event-51/save-reload parity.
