# Preserve signed native `_agedrug` values in the save model

## Finding

The importer previously replaced negative `_agedrug` values with zero even though the installed `person._agedrug` field is a signed Int32. The hash-pinned lifespan analysis maps `agemax` as the age-table value plus `agedrug * 100`, and the native setter writes the field directly. The local importer and archive projector now preserve the signed source value; local save validation accepts the same signed Int32 range.

## Verification

- `test/native-save-import.test.mjs`: 107 tests pass, including import of `-2`, the mapped maximum-age calculation, projection of an edit to `-3`, and source archive immutability.
- Source syntax checks and scoped `git diff --check` pass.
- Evidence: `research/evidence/native-lifespan-pill-analysis.json`, `research/evidence/reports/20261114-native-live-person-int32-fields.md`, and `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`.

Native build 1.368 was unavailable. This verifies local signed-field import/save behavior against the mapped field and age formula; controlled negative-value app behavior remains unknown.
