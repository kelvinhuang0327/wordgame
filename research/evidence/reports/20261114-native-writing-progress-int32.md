# Native book-writing progress uses signed Int32 semantics

Date: 2026-11-14 (Asia/Taipei)

## Evidence

The pinned `root.ccrect1` instructions load `person._writenum` with `LDR W` at
`0x00BD23A0`, increment with `ADD W` at `0x00BD23A4`, and pass the result to
`person.set_writenum`. The completion path reloads the counter and
`dns.writetime`, compares them with `CMP W` (`0x00BD2404`), and returns only
when the signed updated value is below the threshold (`B.LT` at
`0x00BD2408`). The recovered threshold is 360. The same-build person
declaration identifies `_writenum` as `Int32` at `+0xF0`.

This means present values across the signed Int32 domain are valid source
state. Each tick wraps at 32 bits before the signed comparison; a value already
at or above 360 completes on its next tick. Missing `_writenum` still uses its
native zero default.

## Repair

- Native import and local-save validation preserve every signed Int32 counter
  and reject values outside that field type.
- Sect writing increments with signed 32-bit wrap before checking the 360
  threshold.
- Archive projection preserves signed counters on copied and sparse-repair
  rows.
- The library view shows the stored signed value, clamps only the visual
  progress bar, and reports at least one xun until the next threshold check.
- The book-writing analyzer now asserts these source contracts and records the
  updated implementation hashes.

## Verification

- Focused game, import, archive-projection, and UI tests: 5 passed, 0 failed;
  899 unrelated cases skipped.
- JavaScript syntax checks and scoped `git diff --check`: passed.
- `python3 -B scripts/analyze_native_book_writing.py`: passed and regenerated
  `research/evidence/native-book-writing-analysis.json`.

## Remaining gap

The native build 1.368 app is unavailable for controlled import, tick, and
save/reload comparison. This repair aligns the prototype with pinned static
behavior and focused regressions; it does not close matrix row 17 or establish
complete book generation, Unity RNG, or original-app behavior equivalence.
