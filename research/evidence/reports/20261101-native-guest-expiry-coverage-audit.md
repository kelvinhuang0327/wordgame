# Native guest-event expiry coverage audit (2026-11-01)

This audit adds explicit coverage rows for event 57 and event 60 expiry. Both routes already have local models; they were absent from `replica-matrix.csv`. The original app was not launched or interacted with during this audit. Native conclusions below come from the existing hash-pinned static evidence.

## Event 57

- **Native evidence:** [`native-guest-event57-expiry-disassembly.txt`](../native-guest-event57-expiry-disassembly.txt) pins the `person.addday` event-57 switch entry at `0x00B0FEBC`, which branches to the shared `root.guestevent` tail at `0x00B12DF4`. The tail resolves the current person by ID and calls `root.guestevent`. [`native-defense-guest-event-disassembly.txt`](../native-defense-guest-event-disassembly.txt) supplies the family-seven gate and selector behavior.
- **Local model:** [`game.mjs`](../../../src/game.mjs) `advanceNativeGuestEvent57Expiry` re-enters the family-seven selector when its known inputs permit it. A known non-seven family is a no-op; missing family, identity, enemy-list, or RNG inputs remain explicitly unresolved.
- **Verification:** the focused event-57 expiry and UI gate tests pass 3/3. The latest full project suite passed 825/825 on 2026-11-01.
- **Still unknown:** Unity RNG seed/state and cross-system call order, per-save enemy-list order, controlled original-app behavior, and timer/render parity.

## Event 60

- **Native evidence:** [`native-guest-event60-expiry-analysis.json`](../native-guest-event60-expiry-analysis.json) maps the expiry gate and state transition. With `enemy0 == -1`, the path adds tag 15, writes the sect-history record with the pre-transition family, changes family to 7, clears native jobs at or above 2, then enters `root.guestevent`. [`native-guest-event60-history-analysis.json`](../native-guest-event60-history-analysis.json) maps the three-segment chronicle output, localized `eventt600` text, and the pre-`root.redate` year-cache timing. The latter links `root.ctoday → person.addday → root.addhistorya → history.re` before `showlrect0 → root.redate`; `root.addhistorya` synchronously formats using `root.ints['year']`.
- **Local model:** [`game.mjs`](../../../src/game.mjs) `advanceNativeGuestEvent60Expiry` applies those known effects and preserves unresolved results when required state is absent. [`native-history-display.mjs`](../../../src/native-history-display.mjs) renders the recovered sect-history row. The event captures the prior cache before the calendar refresh, including at the annual boundary.
- **Verification:** `python3 -B scripts/analyze_native_guest_event60_history.py` pins the formatter and year-cache call order. The event-60 annual-boundary regression confirms the history records year 1 while the following refresh advances the cache to year 2. The full project suite result is recorded in `validation.json`.
- **Still unknown:** Unity RNG seed/state and draw ordering, per-save enemy-list order, controlled original-app callback output, chronicle wrapping/click behavior, and overall gameplay parity.

These are partial models. The static routes and local tests do not establish live execution or full original-game equivalence.
