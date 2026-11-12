# Sparse-repair malformed face preservation

Date: 2026-11-12 (Asia/Taipei)

## Finding

The hash-pinned `root.loadgame` face loader rejects null and empty arrays before key assignment, but any non-empty `Int32[]` reaches `vector[0]` and `Dictionary.set_Item`. After sparse-person rekeying, the load coroutine probes `dns.personsface` by the target ID. A present short vector is therefore a successful dictionary-key hit even though it is not a renderable 22-slot portrait.

The prototype previously retained only renderer-valid vectors in `nativeOrphanPersonFaceVectors`. A sparse-repair target with a present short vector consequently looked like a missing key and received the empty-string `JsonUtility.ToJson(null)` queue entry.

## Change

- Native import now retains the final raw non-empty face vector by ID separately from the renderer-valid appearance map, preserving last-write-wins behavior.
- Sparse repair restores a face only when it passes the 22-slot renderer shape. If a raw target vector exists but fails that shape, the prototype keeps the source vector as archive-only data and does not enqueue the null-miss value.
- The original decoded `persons_face` row remains in the projected archive. The game-save validator accepts the raw archive-only vector without treating it as renderable input; inheritance paths continue to validate the full native face shape before use.

## Verification

- Focused sparse-repair, target-face, and malformed-face import regressions: 5 passed, 0 failed, 59 unrelated tests skipped.
- `node --check` passed for `src/game.mjs`, `src/native-save-import.mjs`, and `test/native-save-import.test.mjs`.
- Regression confirms a present short target vector is retained, does not become an empty-string miss, remains in the source archive projection, and does not become a renderer appearance.

## Remaining scope

The exact non-empty `JsonUtility.ToJson` output for a malformed vector, the renderer's behavior with malformed input, and controlled original-app load/save/restart remain unverified. The known but unresolved malformed-vector queue call is now tracked for both regular imports and sparse-repaired people. Row 15 remains `PARTIAL_MODELED`.

## Follow-up: unresolved saveface writes

The pinned load coroutine calls `savenewface` for a present face key as well as for a lookup miss. The earlier change preserved the malformed source row and avoided classifying it as a miss, but it did not retain the known save-queue call. The importer and sparse-repair path now record a present malformed vector as an `unresolved-native-face-vector-json` queue entry with its raw vector. The archive projector keeps the imported row, marks that person's face projection skipped, and the existing native-ZIP guard blocks export. It does not invent the non-empty serializer result.

Verification: `test/native-save-import.test.mjs` and `test/native-archive-view.test.mjs` pass 129/129 combined; the focused native-ZIP UI guard passes 1/1; JavaScript syntax checks pass. Exact non-empty serialization, malformed rendering, and original-app reload acceptance remain open.
