# Native event 57 writer gap

Date: 2026-11-13 (Asia/Taipei)

## Finding

The hash-pinned `person.adday()` listing contains multiple event-57 personal and sect-history write clusters. One cluster stores event 57 in the personal input at `0x00B13074` and calls `person.addhistory` at `0x00B130D4`; it then writes a sect row beginning at `0x00B13100` and calls `root.addhistorya` at `0x00B13164`. Other event-57 clusters occur around `0x00B1B424–0x00B1B630`.

## Expiry-branch cross-check

`research/evidence/native-guest-event57-expiry-disassembly.txt` maps event 57 to `0x00B0FEBC`, which branches directly to the shared `0x00B12DF4` tail. That tail resolves the current person ID, calls `root.guestevent`, then returns to the common `person.adday` continuation. The pinned expiry path has no event-57 `person.addhistory` or `root.addhistorya` call. The separate event-57 write clusters elsewhere in `person.adday` therefore cannot be assigned to this expiry route from their event ID alone.

## Current local boundary before the personal formatter follow-up

- `src/game.mjs` has no local event-57 personal-history producer; the event-57 expiry implementation only re-enters the `root.guestevent` scheduling path.
- The personal formatter/renderer and complete event-57 resource bindings were not yet checked in at this report's initial writing.
- Because multiple writer clusters exist, the observed event ID alone does not establish which payload belongs to the local expiry path or which person should own each personal row. No archive projection was added.

## Minimum evidence to resume

Pin the event-57 formatter branch and every relevant writer callsite, including payload field mapping, owner identity, sect/personal call order, and the relationship between the writer route and the modeled local event producer. Then add the producer/decoder/projection only for rows whose owner and exact payload are established.

The event-57 expiry row remains partial. This report does not claim original-app behavior or save acceptance.

## 2026-11-13 follow-up

The event-57 expiry/history ambiguity is narrowed: the expiry handler itself writes no event-57 history. Personal/sect event-57 clusters from other `person.adday` branches remain unmapped and belong to save compatibility work (matrix row 15). No product code changed; this is a static control-flow boundary only.

## Personal-history follow-up

`scripts/analyze_native_event57_personal_history.py` now pins the event-57 personal formatter, its seven-value input and seven output segments, three personal writer callsites, and the `persons_log` row schema. `src/native-archive-view.mjs` and `src/native-history-display.mjs` now decode/render the bounded five-tail personal row. The formatter accepts `familyCode=-1` as a sentinel and uses `equip{category}_{id}` for the referenced item.

This resolves the personal formatter mapping only. The three writer triggers and runtime owner values are not connected to the local event-57 expiry model; the two sect-history writer paths and their archive/display lifecycle remain separate and unresolved. The item name must also be present and uniquely resolvable for the local renderer to emit the row. See [the event-57 personal-history report](20261113-native-event57-personal-history.md) and [the hash-pinned analysis](../native-event57-personal-history-analysis.json).

## 2026-11-13 sect formatter follow-up

`scripts/analyze_native_event57_sect_history.py` now pins the `history.re` event-57 branch, both six-integer `root.addhistorya` writer arrays, all six formatter slots, their StringLiteral keys, and localized resource values. `nativeSectEvent57Display` maps those slots into the local sect-history view, and the sect-history save validator accepts the pinned record shape.

The formatter/display subgap is closed for records with resolvable resources and equipment. The two writer triggers and their runtime owner values remain unconnected to the local event-57 expiry route; the expiry branch itself still has no event-57 history write. No original-app replay or product tests were run for this increment. See [the sect-history analysis](../native-event57-sect-history-analysis.json).

## Writer-context follow-up

The hash-pinned writer context now identifies the personal-history receiver registers: X21 at `0x00B130D4`, X21 at `0x00B1B4AC`, and X19 at `0x00B1B568`. In the latter cluster, `person._guest` at `+0x158` gates only the `0x00B1B4AC` row; a true value skips to the following X19 personal row and then the sect writer. Multiple `person.adday` paths enter that cluster, so this gate does not identify a unique event trigger. The concrete runtime person IDs remain unknown.

The sect arrays are now pinned slot by slot. The first is `[57, X21.id, X19._fami, X19.id, X23.categoryId, X23.nativeId]` at `0x00B13164`, paired with the `X21` personal writer at `0x00B130D4`. The second is `[57, X19.id, -1, person.enemy[X20], X26.categoryId, X26.nativeId]` at `0x00B1B630`, paired with the `X19` personal writer at `0x00B1B568`; the gated `X21` personal call at `0x00B1B4AC` is separate. The `-1` is written immediately before that cluster continues (`0x00B1B4B0–0x00B1B4B4`). The value stored in the fourth slot is returned by `List<Int32>.get_Item(X20)` from `person.enemy` (`+0x150`) and then stored at `0x00B1B5FC`; the method declaration and call are separately hash-pinned. This resolves the stack value's source, but not the runtime trigger, actual IDs, how this writer route is reached, or save/reload lifecycle. See the updated [sect-history analysis](../native-event57-sect-history-analysis.json).

The sect display now has a focused regression covering all six output slots, native year source, related-person consistency, category bounds, and duplicate equipment identity rejection: `node --test --test-name-pattern='event-57 sect slots' test/native-history-display.test.mjs` passed 1/1 (88 unrelated tests skipped). This verifies the local formatter implementation against the pinned slot map; it does not establish original-app display or save/reload parity.

The sect-save validator and `nativeSectEvent57Display` now enforce the same writer-backed family-code domain (`-1..7`) and reject a negative ID in the fourth payload slot. The personal-history save validator now recognizes the exact six-value event-57 row shape decoded from `persons_log`, including its seven-value year-prefixed input payload. Regressions accept both family-code boundaries and reject out-of-domain values, negative IDs, malformed equipment references, and mismatched or truncated inputs. A cross-module archive test confirms the decoded personal row passes save validation. The latest combined focused archive/game/display selection passes 6/6 (665 unrelated tests skipped). These are local schema fixes; the runtime writer trigger, owner attribution, and build 1.368 save/reload acceptance remain unverified.

## Personal archive projection follow-up

`projectNativeDeadPersonArchive` now serializes a non-imported event-57 personal row only when its year-prefixed input payload and unique `nativeHistorySequence` are valid. It writes the enclosing person's ID as the `persons_log` owner, preserving the distinction between the history receiver and the first ID inside the six-value event payload. The regression checks ordering, skips missing-sequence, duplicate-sequence, and malformed records, decodes the projected rows, and verifies native save encode/decode round-trip without mutating the source archive. The focused event-57 selection passes 6/6 (665 unrelated tests skipped). This closes the local archive-projection gap for already modeled records; no local expiry producer is inferred, and native writer-trigger integration and original-app acceptance remain open.

An optional REA/Ghidra containing-procedure query exceeded the Codex client deadline at 300 seconds and returned no REA Evidence. It was not retried. The slot-source finding above comes from the existing hash-pinned local ISIL and Cpp2IL declarations only; no native-app replay was performed.
