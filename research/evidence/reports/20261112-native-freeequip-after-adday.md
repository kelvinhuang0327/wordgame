# Native `freeequip` recount after same-xun `adday`

Date: 2026-11-12 (Asia/Taipei)

## Finding

The hash-pinned `root.ctoday` body calls `person.cday` and `person.adday` before it initializes and writes the five-category `freeequip` recount. The previous prototype placement ran the recount before the per-person callbacks, so equipment created during the same xun was omitted until a later update.

## Change

- Move the complete-collection `freeequip` recount to after all per-person processing in `advanceSeason`.
- Preserve the imported counter when any equipment collection or `mar` value is unknown.
- Extend the native auto-recruitment integration regression. It creates two undamaged items during `adday`, injects a known native counter at the event-branch draw, and verifies that the end-of-xun recount writes `freeequip = 2`.
- Extend the hash-pinned analyzer to verify both `cday`/`adday` call-site pairs precede the native recount accumulator and store.

## Verification

- `python3 -B scripts/analyze_native_championtime_controls.py`: PASS.
- `node --test --test-reporter=spec --test-name-pattern='native freeequip recount counts undamaged equipment across all five categories' test/game.test.mjs`: 1 passed, 455 filtered.
- `node --test --test-reporter=spec --test-name-pattern='advanceSeason runs each person cday before adday' test/native-autorecruitment.test.mjs`: 1 passed, 18 filtered.
- Row-15 sparse-repair/import candidate selection: 2 passed, 127 filtered; local candidate field order and codec round-trip remain covered.
- The focused source and analyzer checks do not establish original-app runtime timing, generated `.sa` reload acceptance, or save/reload parity.

## Remaining scope

The static call order and prototype same-xun recount are verified. A controlled original-app replay and save/reload comparison remain open, along with tournament schedule/result, prize transfer timing, candidate-field completeness, and original-app layout/input parity. Matrix row 18 remains `PARTIAL_MODELED`.

## Current source hashes

- `src/game.mjs`: `d5b9fc10d2c4b7e4b2a7c3e8ce9d9e662919bc75d2ec6583c4a89aa360bcc470`
- `test/game.test.mjs`: `06ac2007e2b13ee048264ef4fdaa838a10c3567f547faf780e75865228bbcc0c`
- `test/native-autorecruitment.test.mjs`: `770605e06a4520830902e41748d87e87f18c311e85bf78c2381a2b0f9cc3d3d2`
- `scripts/analyze_native_championtime_controls.py`: `6061fda753e1a00efe710998d3a4e0196693409c7f5b1c23484649ab9cea0449`
- `research/evidence/native-championtime-controls-analysis.json`: `8eeb49e151fd8c8ebc9a21bf8ab970303cc73ccae01b688cc8e1fdc84c96e7f1`
