# Championship prize row identity

Date: 2026-11-12 (Asia/Taipei)

## Finding

The native `root.showchampion` picker uses zero-based ordinals as temporary dictionary keys, but those keys are not the equipment identities shown to the row callbacks. `root.show10equip` captures the row's `equip` object and loads `equip.id` into the row closure's `id` field. The row detail callback passes that captured native equipment ID, category, and picker page to `root.disequiplist`.

The prototype renders each championship row with `data-equipment=item.id`, and its selection handler resolves that same ID. A focused UI regression clicks equipment ID `901` and confirms that exact item becomes selected. The callback identity is now mapped; exact Unity layout and live display/scroll behavior remain outside this evidence.

## Evidence and verification

- `scripts/analyze_native_championship_prize_selector.py` now hash-pins the native `show10equip` row capture, `<>c__DisplayClass254_1` fields, `b__2` callback arguments, and `disequiplist` register mapping in addition to the prize-list ordinal and category order.
- `python3 -B scripts/analyze_native_championship_prize_selector.py`: PASS.
- Focused `native championship gate and championtime countdown` engine regression: PASS, 1/1; 455 filtered.
- Focused `battle page separates the championship entry gate from demon-hunt controls` UI regression: PASS, 1/1; 129 filtered. This includes row selection by equipment ID `901`.
- Full suite and original-app interaction were not run.

## Remaining gaps

Original-app visual layout and scroll/input behavior, free-equipment recount timing against same-xun mutations, full candidate fields and Unity RNG parity, complete master enumeration, prize transfer timing, tournament outcomes, and end-to-end runtime parity remain unresolved. Matrix row 18 remains `PARTIAL_MODELED`.
