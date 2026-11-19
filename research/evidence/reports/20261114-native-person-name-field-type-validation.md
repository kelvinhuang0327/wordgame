# Native person name field type validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The same-build Cpp2IL `person` layout declares `namel` and `namef` as `System.String` fields (`.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`, offsets `+0x18` and `+0x20`). The importer previously converted any present JSON value with `String(...)`, so malformed values such as a number or object could become fabricated native name parts and later be copied into a generated person's local name state.

## Repair

- Present non-null `namel` or `namef` values must be strings at the live-person import boundary.
- Missing or null name fields remain importable as unknown; the importer omits `nativeNameParts` instead of synthesizing an empty-string pair.
- The existing local display fallback remains available, while paths that require exact native name parts can fail closed.

## Verification and limits

- Added a focused regression for wrong-typed values, missing/null values, and the display fallback.
- Focused native-import regression: PASS, 1 selected; 89 filtered.
- `node --check` passed for the importer and its test; scoped `git diff --check` passed.
- This is a local type/provenance repair. Controlled build 1.368 import/export and native-app reload acceptance remain unavailable; matrix rows 4 and 15 remain partial.
