# Native person-row schema and order correction

Date: 2026-11-12 (Asia/Taipei)

## Finding

The installed same-build `livepersons_n_value.sa` contains 3,486 live-person records. The read-only directory analyzer found one field-order variant across all 3,486 rows: 64 keys in the order declared by `person.cs`, excluding its runtime `history` field. The separate `persons_log.sa` table carries the persisted personal-history payloads.

The sparse-load repair candidate previously appended `history: []` to a live-person row. That key is absent from every observed native live-person row, so the candidate did not match the observed row schema. Its other conditional keys follow the observed order after this correction.

## Change

- Sparse-repair candidate rows now follow the observed 64-key native field order.
- The live-person candidate no longer emits `history`; it remains runtime state with its event payloads stored separately in `persons_log`.
- `_history` remains conditional. This correction does not claim its cache content is known after UI or later gameplay activity.
- A partial candidate continues to block native `.sa` ZIP export.

## Verification

- `node scripts/analyze_native_save_directory.mjs --summary`: PASS. It observed one schema/order variant across 3,486 live rows and completed an in-memory round-trip for 18 plaintext tables and six encrypted maps with no mismatches or writes to the installed save.
- Focused sparse-repair candidate and local codec round-trip: PASS, 1/1; 62 unrelated tests filtered.
- Focused sparse-repair import integration: PASS, 1/1; 60 unrelated tests filtered.
- `node --check` for the changed module, test, and analyzer: PASS.
- Hash-pinned person-constructor, dependent startgame-consumer, and fresh-founder-rate analyzers: PASS.
- Full suite and original-app `.sa` reload: NOT RUN.
- The optional REA/Ghidra `qsavegame` dossier exceeded the client 300-second tool deadline and returned no result; this correction relies on the installed read-only save schema and same-build field declaration instead.

## Remaining scope

The exact `_history` cache after later activity, all creator/helper mutations, runtime queue replacement/mutation outside the pinned `qsavegame` append/clear path, null/empty face-row exception behavior, arbitrary dictionary serialization order, generated `.sa` acceptance, and controlled original-app save/reload remain unresolved. The hash-pinned `dns..cctor` queue construction, `root.qsavegame` append-and-clear writer behavior, and duplicate `persons_face` load precedence are documented separately in `20261112-native-persons-face-last-write-wins.md`. Matrix row 15 stays `PARTIAL_MODELED`.
