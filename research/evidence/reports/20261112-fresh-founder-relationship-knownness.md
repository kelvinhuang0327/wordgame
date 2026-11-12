# Fresh founder relationship knownness for event 81

## Scope

This corrects two related gaps in matrix row 4, “Person creation and naming,” and row 17, “Sect-wide technique writing.” A fresh native founder with a selected sex was being treated as having unknown relationship inputs, so the prototype stopped before the mapped event-81 cleanup gates.

## Native evidence

The hash-pinned `person..ctor` disassembly at `0x00B4CA48` allocates and constructs empty `List<Int32>` instances for `children` (`+0xA8`, stores at `0x00B4CC28`), `apprentices` (`+0xB0`, stores at `0x00B4CC4C`), `friends` (`+0x140`, stores at `0x00B4CDB4`), `refriends` (`+0x148`, stores at `0x00B4CDD8`), and `enemy` (`+0x150`, stores at `0x00B4CDFC`). The pinned parameterless `List<T>` constructor installs its empty-items array and does not write `Count`, so each new list starts empty. `root.startgame` creates the founder through this constructor. The corresponding disassembly is in `.research-cache/cpp2il-isil/IsilDump/Assembly-CSharp/person.txt`; the source digest is recorded in `research/evidence/native-person-constructor-defaults-analysis.json`.

## Change

For a native fresh-start founder whose start form supplies sex code 3 or 4, `createGame` now marks the constructor-created relationship snapshot as known. A founder created without a selected sex remains fail-closed. The event-81 path now passes the relationship cleanup preflight and reaches its mapped job gate for the selected-sex fixture; this change does not claim the remaining event-81 creator/RNG behavior is complete.

## Focused verification

- Game regressions: 2 passed, 0 failed; 453 unrelated tests skipped by the name filter. This covers the selected-sex known-list path and the no-sex fail-closed path.
- New-game UI regression: 1 passed, 0 failed; 129 unrelated tests skipped by the name filter. It confirms the selected founder identity is persisted with the relationship-knownness marker.
- The full suite was not run.

## Remaining gaps

The installed app's exact UI binding and persistence of the founder sex selection through `root.startgame` remain unverified. Other event-81 gates, generated-person effects, Unity RNG parity, and controlled original-app output are still partial. Rows 4 and 17 remain partial; this change does not establish gameplay equivalence.
