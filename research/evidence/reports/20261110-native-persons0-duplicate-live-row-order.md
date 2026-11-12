# Native `persons0` order with repeated live save rows

Date: 2026-11-10 (Asia/Taipei)

## Scope

Replica-matrix rows 20, 21, and 27. This increment narrows the importer order
proof for repeated `livepersons_n_value` IDs when every source row is live and
the set of distinct IDs is the dense zero-based range.

## Native evidence

The pinned build's `Dictionary<TKey,TValue>.set_Item` passes
`InsertionBehavior.OverwriteExisting` (`1`) to `TryInsert` at `0x00CC0560` and
`0x00CC0564`. On an existing-key match, the policy branch at `0x00CC2EA4` checks
the overwrite mode, reaches the existing `Entry.value` write through
`0x00CC2F0C` / `0x00CC2F18`, and returns through `0x00CC2F1C` to the success
epilogue. The count increment for a newly inserted key is at `0x00CC2E60` /
`0x00CC2E64`; the existing-key path bypasses it. The alternate generic key
comparison branches converge on the same overwrite policy. The analyzer pins
these IL instructions, raw ARM64 words, source hashes, and the existing
Entry[] enumerator path in `native-event70-candidate-iteration-analysis.json`.

For repeated IDs, native row parsing therefore retains the first dictionary
slot and replaces that slot's value with the last row. JavaScript `Map.set`
has the same first-insertion-position / last-value result. A dense set of
distinct live IDs skips `root.loadgame`'s sparse repair, so its reconstructed
dictionary slot order is provable under the existing no-reorder condition.

## Prototype change

`convertNativeSaveToGame` now allows repeated rows through the dense-order proof
when all raw rows are live and the distinct IDs are exactly `0..N-1`. Sparse
IDs, non-live rows, and later roster mutation remain subject to the existing
unknown or load-repair provenance rules.

The importer regression uses rows `[0, 1, 1]`, asserts proven order `[0, 1]`,
and checks that the last row's name wins. A non-dense duplicate set remains
unknown. End-to-end prototype regressions import rows `[0, 1, 2, 0]` and advance
events 55, 65, and 70. The event-55/65 regressions make the first candidate fail
its threshold and select the second candidate; both assert the shared order
proof, last-row source value, and history outcome. Event 70 confirms its first
eligible candidate follows that same proven order.

## Verification

- `python3 scripts/analyze_native_event70_candidate_iteration.py`: PASS; 10
  hash-pinned sources and 26 raw ARM64 words.
- Focused repeated-row regressions: 4 passed, 0 failed, 51 name-filtered tests
  (import provenance plus event-55, event-65, and event-70 scans).
- `npm test`: 1037 passed, 0 failed, 0 cancelled, 0 skipped.

## Remaining limits

- These are prototype regressions only; no controlled original-app event-55/65/70
  replay with repeated live IDs or native `.sa` save/reload acceptance was performed.
- Non-live rows and arbitrary in-session remove/reinsert history remain
  unproven; sparse inputs require the exact modeled load-repair path.
- The global Unity RNG stream and controlled event 55/65/70 outcomes remain
  unverified.
