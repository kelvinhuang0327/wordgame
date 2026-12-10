# Native person.partner signed Int32 import boundary

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `person.partner` as `System.Int32` at offset `+0xA4`. The native relationship completeness helper also accepts the scalar only when it is a signed Int32 greater than or equal to `-1`, with `-1` serving as the no-partner sentinel. The importer previously used `Number.isInteger` alone, so positive overflow and values below `-1` could be marked as known; positive overflow could also enter the local `partnerId` projection.

## Repair

- `partnerId` is populated only for nonnegative signed Int32 values.
- `nativePartnerKnown` is true only for signed Int32 values at least `-1`.
- Invalid or out-of-domain values project to a safe local `null` and remain explicitly unknown; import leaves the decoded source scalar untouched.
- Local save validation now enforces the same `-1..0x7fffffff` domain even when relationship certainty is unknown.

## Verification and limits

- Focused regressions cover import and local-save boundaries: `-1`, `0`, and `0x7fffffff` are accepted; `-0x80000001`, `-2`, `1.5`, and `0x80000000` remain unknown or are rejected as appropriate.
- `node --test --test-reporter=spec --test-name-pattern='person\.partner' test/native-save-import.test.mjs`: PASS, 3 selected tests; 75 unrelated tests skipped by the name filter.
- Cpp2IL type evidence: `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`, `public int partner; //Field offset: 0xA4`.
- This closes only malformed `person.partner` import projection. Native build 1.368 `.sa` reload and rendered behavior remain unverified, and replica-matrix row 15 remains `PARTIAL_MODELED`.
