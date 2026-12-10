# Native fresh-start `work0lv` key presence

## Finding

In build 1.368/4, `root.startgame` creates a new `mydicint` and does not directly write the `work0lv` key. `mydicint.get_Item` returns integer zero for an absent key. The prototype had materialized `work0lv: 0` during fresh-game creation, which gave the right read value but a different saved dictionary shape.

## Change

- Removed `work0lv` from `NATIVE_FRESH_START_INT_DEFAULTS`; fresh starts now leave the key absent.
- Kept the main-peak preview's zero fallback through `getNativeMainPeakUpgrade`.
- Added regression coverage that a funded upgrade creates `work0lv` when the native setter first writes it.
- Updated the overview test to distinguish an absent saved key from its effective read value of zero.

## Evidence and verification

- `python3 -B scripts/decode_native_fresh_start_work_defaults.py` passes; its pinned direct-setter inventory confirms no `work0lv` write. `research/evidence/native-fresh-start-work-defaults-analysis.json` records the same evidence and pins the fresh dictionary initialization, complete direct integer setter inventory, and `mydicint.get_Item` zero default. The direct key inventory contains `writer`, `work{2..6}boss`, `championtime`, `fighttar`, `gongde`, `autoselect`, `gamespeed`, and `savetime`; it has no `work0lv` write.
- Focused game tests: **2 passed, 0 failed**. Focused overview UI test: **1 passed, 0 failed**.
- The row-10 work default remains only partially modeled: indirect startup mutations and controlled original-app save/reload behavior were not verified. The full suite was not run.
