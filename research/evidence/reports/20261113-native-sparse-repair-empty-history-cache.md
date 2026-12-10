# Sparse-repair empty `_history` cache projection

Date: 2026-11-13 (Asia/Taipei)

## Finding

- The read-only same-build save analyzer found 3,486 live-person rows, each with `_history` shaped as `array[0]<>`. Its in-memory rebuild/decode round-trip had zero table or map mismatches and wrote nothing to the installed save.
- A scan of all 48 Cpp2IL `Assembly-CSharp` C# files found one `_history` occurrence: the `person` field declaration at `person.cs:32`. The pinned `person.cs` SHA-256 is `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`.
- Same-build `person.addhistory` appends to runtime `person.history` at `+0x50`; the separate persisted event rows go to `persons_log.sa`. The constructor initializes `_history` at `+0x48` as a fresh empty list.
- The known-constructor marker is set on newly created people. Imported native rows keep their source records and do not receive that marker, so this projection does not replace an imported cache.

## Change

Sparse-repair candidates now emit `_history: []` whenever constructor-empty provenance is known, even when modeled personal events exist. The runtime `history` field remains omitted from the live-person JSON row. This corrects the candidate’s same-build shape/value projection for newly created repaired people while keeping existing source rows unchanged.

## Verification

- Read-only `node scripts/analyze_native_save_directory.mjs`: PASS; 3,486 live rows, all `_history` arrays empty; 18 plaintext tables and six encrypted maps round-tripped with zero mismatches; no installed-save writes.
- `node --test --test-name-pattern='native archive exports a partial candidate row for a mapped sparse-load repair person' test/native-archive-view.test.mjs`: PASS, 1/1; 66 filtered.
- `node --test --test-name-pattern='sparse repaired persons0 order follows creator insertion history, not roster commit order' test/native-save-import.test.mjs`: PASS, 1/1; 68 filtered.
- JavaScript syntax checks and `git diff --check`: PASS.
- Full suite and controlled original-app save/reload: NOT RUN.

## Remaining scope

The sample covers one installed build and snapshot. Non-empty `_history` values from other builds, writes through reflection or other assemblies, generated `.sa` acceptance, and controlled original-app reload/resave remain unverified. Save compatibility row 15 remains `PARTIAL_MODELED`.
