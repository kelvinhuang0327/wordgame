# Native age Int32 display fallback

Date: 2026-11-14 (Asia/Taipei)

## Finding

The same-build `person` layout declares `_age` as `System.Int32` at `+0x6C` (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`). The importer correctly marked negative or fractional values as unknown for native age gates, but its playable display field only truncated and lower-clamped the source number. A finite value above `0x7fffffff` could therefore appear as a real, enormous age even while native age-dependent operations were disabled.

## Repair

The importer now exposes `_age` as the playable age only when it is a nonnegative signed Int32. Other values use the existing safe display fallback `0`, retain `nativeAgeKnown: false`, and remain unchanged in `nativeImportedRecord` and the decoded source archive.

## Verification and limits

- Added a regression for `_age = 0x80000000`; it verifies fallback age `0`, unknown native-age status, blocked local age advancement, and source-row preservation.
- Focused negative-age, out-of-Int32-age, and malformed-age-counter checks passed 3/3 selected tests.
- Native build 1.368 import/reload acceptance was unavailable; this verifies only the local importer and its provenance boundary.
