# Native live-person finite-number validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The Cpp2IL `person` schema declares `_exp` as `System.Single`, `_age` and `_agecount` as `System.Int32`. The import boundary checked these values with JavaScript's global `isFinite`, which coerces values before checking them. Numeric strings such as `"25"` therefore passed the source-row filter; `_exp` could then be copied as a string into the playable record, and age fields could be silently coerced during display projection.

## Repair

`validLivePersonRecord` now uses `Number.isFinite`, which accepts finite JSON numbers without accepting coercible strings. Existing explicit unknown-age handling remains in place for numeric but non-native values such as a negative age or fractional age counter; this change only rejects values with the wrong JSON value type.

## Verification and limits

- A focused regression covers numeric-string `_exp`, `_age`, and `_agecount` values and requires the importer to reject those rows.
- `node --test --test-reporter=spec --test-name-pattern='numeric strings in live-person numeric fields|native import keeps a clamped negative age explicitly unknown|native import does not advance a malformed age counter' test/native-save-import.test.mjs` passed.
- Source syntax and scoped `git diff --check` passed.
- This is local schema validation. Native build 1.368 save import/reload remains unavailable; matrix row 15 remains partial.
