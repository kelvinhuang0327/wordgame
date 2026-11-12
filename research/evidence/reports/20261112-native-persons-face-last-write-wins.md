# Native `persons_face` duplicate-row precedence

Date: 2026-11-12 (Asia/Taipei)

## Finding

The same-build `root.loadgame` coroutine reads `/persons_face`, traverses its decoded row list with `List<Int32[]>.Enumerator.MoveNext`, loads slot 0 of each non-null, non-empty `Int32[]` as the dictionary key, and calls `Dictionary<Int32, Int32[]>.set_Item` with that key and the full vector. Since rows are assigned in serialized list order, a later row with a repeated ID replaces the earlier dictionary value.

The prototype importer uses the same order: it assigns each valid-key row to a `Map` before validating the final vector's renderer shape. Its regression now verifies that a malformed short vector in the final duplicate row shadows an earlier valid vector; the importer does not incorrectly resurrect the earlier appearance.

This closes the duplicate-row precedence evidence gap for non-empty rows. It does not establish general load equivalence.

## Follow-up: null and empty vectors

The native loader checks the deserialized vector reference and its length before reading slot 0. A null vector reference takes the pinned `System.NullReferenceException` path; an empty vector takes the pinned `System.IndexOutOfRangeException` path when slot 0 is read. Both happen before dictionary assignment. The importer previously skipped these rows and continued, which could accept an archive the native loader would not proceed through. It now fails before constructing game state and sets `error.name` to the corresponding native exception name. The local importer also maps an absent decoded `re` field to the null-reference case, but native handling of a JSON row with a missing field is not yet established. Native message/stack details and malformed JSON behavior remain unknown.

## Evidence and verification

- `scripts/analyze_native_event81_113_prompts.py` pins the installed `UnityFramework`, metadata, `root.loadgame` ISIL, `Dictionary` ISIL, and `List<T>.Enumerator` ISIL. It verifies the `/persons_face` literal, enumeration call and loop edge, slot-0 key load, `dns.personsface` field access, and `Dictionary.set_Item` call. It also follows the null/empty branches through the native throw helpers and pins the `NullReferenceException` and `IndexOutOfRangeException` type strings.
- `scripts/analyze_native_person_face_lookup_miss.py` verifies raw ARM64 words in the same UnityFramework, resolves the null branch's runtime-metadata slot at `0x1E582B0`, and decodes its StringLiteral handle to metadata literal 0: the empty string. It also verifies the native call chain from `loadgame` to `savenewface`, `JsonUtility.ToJson`, and `List<String>.Add`.
- The load coroutine does not test `TryGetValue`'s bool result. When `dns.root0` exists, it passes the out-vector to `savenewface`; on a miss that vector is null. The pinned `ToJson(null)` result is `""`, and `savenewface` appends that value when its queue wrapper/list exist.
- The importer now distinguishes absent keys from present-but-invalid vectors. It queues the empty serialization for absent IDs in person order, and archive projection preserves it as a JSON string value without inventing a face vector.
- The same pinned `root.qsavegame` analysis also verifies the writer side: queued face rows are appended to `persons_face.sa`, then `List<String>.Clear` runs after `StreamWriter.Write`; this writer does not deduplicate IDs. The hash-pinned `dns..cctor` also creates `dns.saveface` as `mylist<String>` and its `List<String> re` field. The static initializer closes the missing queue-construction evidence; queue replacement/mutation outside the pinned append/clear path and original-app acceptance remain open.
- Focused `native load queues JsonUtility empty-string output only for a missing face key` regression: PASS; present malformed vectors are checked separately to ensure they are not misclassified as misses.
- Focused `native archive preserves a queued JsonUtility null result as an empty JSON-string value` regression: PASS; encoded/decode round-trip preserves the empty value.
- `python3 scripts/analyze_native_person_face_lookup_miss.py`: PASS; `python3 scripts/analyze_native_event81_113_prompts.py`: PASS.
- Focused `native person face import follows last-write-wins` regression: PASS, 1/1.
- Focused `native person face import rejects missing, null, and empty vectors before creating a partial game` regression: PASS, 1/1; it checks matching `error.name` values and archive immutability.
- `node --test test/native-save-import.test.mjs`: PASS, 63/63. `node --test test/native-archive-view.test.mjs`: PASS, 64/64.
- The original app was not run with a generated archive; ZIP acceptance and load/save/restart behavior remain unverified.

## Remaining gaps

- Native error type names and null-serialization result are now hash-pinned and mirrored locally. Exact native error messages/stack behavior and missing-field/malformed JSON deserialization remain unresolved.
- The static queue path establishes the empty-string append when `root0` and `saveface.re` exist. It does not establish whether an original-app archive containing that row reloads successfully.
- `dns.saveface.re` construction is hash-pinned in the static constructor for the installed build. Runtime queue replacement/mutation outside the pinned `qsavegame` append/clear writer and original-app archive acceptance remain unverified.
- The static loader evidence does not establish generated `.sa` acceptance or controlled original-app save/reload.

Matrix row 15 remains `PARTIAL_MODELED`.
