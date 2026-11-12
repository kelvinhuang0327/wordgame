# Ordered native face save queue: current-tree evidence

Date: 2026-11-10 (Asia/Taipei)

## Scope

The prototype now uses `nativeFaceSaveQueue` to retain copied 22-slot face vectors in append order. Repeated calls for the same person ID remain separate entries, matching the pinned native `root.savenewface` append behavior instead of collapsing updates into a per-person boolean.

The ordered projection covers the mapped creator, imported-face, sparse-load restore, founder, and confirmed championship decision routes. Legacy saves that have only `nativeFaceSaveQueued` still use the compatibility fallback of one current vector per marked person; that fallback cannot recover older same-ID snapshots or exact historical order.

## Evidence and verification

- `scripts/analyze_native_event81_113_prompts.py` passed and regenerated `native-event81-113-prompt-analysis.json`. It pins `root.qsavegame` appending queued rows to `persons_face.sa` and clearing `dns.saveface.re` after the write, with no ID deduplication in that writer.
- `test/game.test.mjs` covers copied queue snapshots for repeated person IDs and rejects a queue row whose embedded ID does not match its person ID.
- `test/native-save-import.test.mjs` covers ordered snapshots for restored imported faces and the sparse-load restored-face marker.
- `test/native-archive-view.test.mjs` covers explicit queue order, repeated IDs, archive immutability, and table encode/decode round-trip.
- The two previously classified adday face callers are connected for known-input paths: `createNativeAddayPartnerChild` handles the beanface child route and `createNativeAddayPet` handles the randomface pet route. The hash-pinned analyzer checks that both helpers are invoked from `advanceSeason` and enqueue their resulting face snapshots.
- The existing current-tree full Node test run completed with 1,014 passed, 0 failed, 0 cancelled, and 0 skipped on Node v20.19.5.

## Remaining limits

- The prototype queue is not an observation of the installed app's runtime queue contents.
- `root.loadgame` missing/null `TryGetValue` output serialization, duplicate-row reload precedence, and original-app `.sa` acceptance/save/restart remain unverified.
- The adday `savenewface` routes at `0x00B19FE8` and `0x00B1D2FC` are wired for their mapped known-input paths, but unresolved alternate predecessors, other creator side effects, whole-xun Unity RNG order, and original-app output remain open.
- Portrait rendering parity and whole-xun Unity RNG state/order remain unresolved.

Affected matrix rows: 4 (person creation and naming), 15 (save compatibility). Both remain partial; this increment does not establish original-app behavior equivalence or close either row.
