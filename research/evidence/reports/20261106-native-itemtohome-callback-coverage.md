# Native itemtohome callback coverage

Date: 2026-11-06

## Scope

The pinned `person.itemtohome` caller inventory contains 12 direct calls in the analyzed `person` and `root` methods. Its `root.doevent` cases with itemtohome calls are event 35, event 52, event 71 (source and child), event 78, and event 165. Event 36 is a fall-through case but has no itemtohome call.

The current callback implementation applies the native owner write to each resolved equipment slot, then refreshes equipment, book, and legacy effect vectors to the extent the person's source records are known. Focused assertions now directly cover the previously under-asserted event 52, event 71, and event 78 routes. Existing event 35 and event 165 tests cover owned gear and the equipment-effect refresh.

## Verification

- `python3 -B scripts/analyze_native_itemtohome_callers.py`: PASS; 12 direct calls and 7 root event cases.
- `python3 -B scripts/analyze_native_person_book_effects.py`: PASS; regenerates the hash-pinned book/effect analysis with corrected runtime coverage notes.
- Focused callback tests for event 35, 52, 71, 78, and 165: 5 passed, 0 failed; unrelated tests were skipped by name filter.
- JavaScript syntax checks for `src/game.mjs` and the three affected test files pass; Python bytecode syntax checks pass for both analyzers.

## Remaining limits

This closes the mapped `root.doevent` itemtohome settlement/effect-refresh coverage for those five event IDs, including both event-71 participants. It does not establish the runtime event trigger/callback timing, the conditions for the other `person.leaveevent` or `root.dischampion` call sites, behavior when source equipment/book/legacy inputs are unavailable, or original-app interaction equivalence. The full project suite was not rerun.
