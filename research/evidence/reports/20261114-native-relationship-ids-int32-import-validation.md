# Native relationship ID signed Int32 import boundaries

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `enemy0` (+0x40), `par0` (+0x5C), `master`, `father`, `mother`, and `partner` (+0x98 through +0xA4) as `Int32`; the corresponding relationship collections (`children`, `apprentices`, `friends`, `refriends`, and `enemy`) are `List<Int32>`. The import projection previously retained any JavaScript integer in these fields and only marked the broader relationship set unknown. Local save validation likewise allowed oversized list IDs and some oversized scalar IDs when relationship certainty was false.

## Repair

- Imported scalar relationship IDs now retain only `-1..0x7fffffff`; malformed values project to `-1` while field knownness stays false.
- Imported relationship lists retain only nonnegative signed Int32 IDs; the decoded source rows remain unchanged and malformed lists remain unknown.
- Relationship completeness, local save validation, and local relationship normalization now use the same signed Int32 domain. Invalid values cannot be promoted back to known state after save normalization.

## Verification and limits

- Focused regressions cover scalar sentinels, Int32 overflow, negative invalid sentinels, safe import projections, source immutability, and local save rejection while certainty is unknown.
- `node --test --test-reporter=spec --test-name-pattern='person\.partner|relationship' test/native-save-import.test.mjs`: PASS, 7 selected tests; 74 unrelated tests skipped by the name filter.
- Type evidence: `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares the scalar and list field types and offsets.
- This repairs local relationship-ID boundary handling only. Build 1.368 `.sa` load/re-save and rendered behavior remain unverified; replica-matrix row 15 remains `PARTIAL_MODELED`.
