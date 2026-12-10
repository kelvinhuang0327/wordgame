# Native retarspeed saved p-slot projection

## Result

For imported native integer maps, the shared roster-slot reader and `calculateNativeWorkTeamRate` now follow the saved `work{type}tar{target}lv` bound. The rate calculation resolves the base work head through `work{type}boss`, the target manager through `work{type}tar{target}boss`, and assistants through their saved `work{type}tar{target}p{index}` person IDs. A missing `lv` or `boss` key uses the pinned native integer-map default of zero; a missing base-boss key uses the pinned retarspeed base value of 100. An explicit `-1` or a person ID absent from the live roster leaves that role empty. A malformed out-of-range ID keeps the rate unresolved. Games without an imported native integer map retain the existing local role-code projection.

This closes the W3–W6 base-boss, target-boss, and assistant p-slot sources for the local retarspeed calculation. Other indirect role changes, seasonal settlement parity, and original-app behavior remain open.

## Pinned evidence

- Target: installed build 1.368/4. The hash-pinned `root.retarspeed(System.Int32 num, System.Int32 tar)` analysis in `research/evidence/native-work-role-paths.json` establishes the `work{type}tar{target}lv` loop bound, indexed `p` key lookup, and `-1` write plus continue for an unresolved person.
- `research/evidence/native-work-system-analysis.json` maps the base-boss and target-boss key families used by `retarspeed` and the native work-rate aggregation.
- `research/evidence/native-work-count-controls-code-evidence.json` pins `mydicint.get_Item` and its missing-key value of zero.
- The retained `Assembly-CSharp/root.txt` source used by the work-role analysis has SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4`.

## Changed behavior

- `src/game.mjs`: imported base-boss, target-boss, `lv`, and `p` keys now control the people, shared roster-slot count, and assistant contributor IDs for `calculateNativeWorkTeamRate`. Existing local-only role-code resolution remains for saves without native integer maps.
- `test/game.test.mjs`: added regressions for saved base-boss and p-slot IDs that disagree with current role codes, missing base-boss/target-boss/p/lv defaults, and retained the imported `_work` rate test with explicit native mappings.

## Verification

- Focused retarspeed, role-slot, and rate-refresh tests: **12 passed, 0 failed** (`test/game.test.mjs`).
- `node --check src/game.mjs`, `node --check test/game.test.mjs`, and `git diff --check`: **PASS**.
- Full suite and original-app comparison: **not run**. The original App is unavailable in this environment.
