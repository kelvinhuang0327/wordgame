# Native autosave dayevent caller census

Date: 2026-11-14 (Asia/Taipei)

## Finding

The build 1.368 `root.dayevent()` body calls `root.savegameloop()`, which decrements the selected `dns.savetime` countdown once per invocation. The earlier autosave analysis listed only `root.mainloop0` as a verified caller. A hash-pinned scan of the complete 161-file Assembly-CSharp ISIL corpus found eight direct `root.dayevent` call sites: seven nonrecursive callers and one self-recursive site.

The seven nonrecursive callers are `root.mainloop0`, `root.useitemv`, `root.useitem2`, `root.dischoosejob1`, `root.doevent`, the game-end callback, and the load-screen coroutine. This confirms the countdown unit is not inherently one calendar xun.

## Repair

- `scripts/analyze_native_autosave_interval.py` now hashes and scans the complete ISIL file inventory, records every direct callsite and distinguishes self-recursion.
- `native-autosave-interval-analysis.json` now stores the seven callers, eight callsite records, instruction indexes, file count, and corpus hash.
- The game regression asserts the census and inventory pin.
- No autosave cadence was added to the browser prototype because the static evidence does not establish an equivalent callback schedule or the completion timing of `qsavegame0` in the browser lifecycle.

## Verification and limits

- `python3 -B scripts/analyze_native_autosave_interval.py`: PASS.
- Focused native autosave evidence test: PASS.
- Static evidence maps caller sites and countdown scheduling. It does not verify native save-file writes or controlled build-1.368 runtime timing. Matrix rows 1 and 5 remain partial.
