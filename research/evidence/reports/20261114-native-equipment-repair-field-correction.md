# Native equipment repair field correction

Date: 2026-11-14 (Asia/Taipei)

## Finding

The previous repair mapping misread the native store at `0x00B9A6D8` as `soulb=true`. The same-build `equip.cs` declaration places `onchange` at `+0x28`, `soulb` at `+0x29`, and `mar` at `+0x40`. In `root.repair(equip)` the instruction at `0x00B9A6D0` stores false to `[e1+0x40]` and the instruction at `0x00B9A6D8` stores true to `[e1+0x28]`; there is no repair write to `[e1+0x29]`.

The local Cpp2IL files have SHA-256 `bd5a8ea9039f41cac74c2732e07f5df4ee3d5abdc1cb29a8fb635f6103149530` (`equip.cs`) and `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7` (`person.cs`). The ISIL dumps have SHA-256 `04c33b62f9b3d32ffa435311ded9d252358e5f23d0fae3948dd3f65bd69a75a4` (`root.txt`) and `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be` (`person.txt`).

## Repair

- `repairEquipment` now clears `mar`, sets `onchange=true`, and leaves `soulb` and its knownness unchanged.
- The recovered `root.repair` route also calls `person.setequip(type, id)` when the equipment has a live owner and the matching category slot is `-1`. The replica now restores the item only when local owner, live state, and empty-slot provenance are known; it marks the person dirty and refreshes modeled effects.
- Native archive projection applies those confirmed `mar` and dirty-flag writes to the effective imported equipment row when the source row proves it was damaged. It preserves `soulb` and the rest of that row.
- The native repair cost and insufficient-resource atomicity behavior remain unchanged.
- The prior repair claim in `equipment-generation-analysis.json`, `replica-unknowns.md`, `validation.json`, and the soul-field knownness report is corrected.

## Focused verification

- Four focused game cases pass: repair costs and atomicity, live-owner re-equipment, known equipment effects after marrow washing, and five independent equipment slots.
- The full `test/native-archive-view.test.mjs` file passes 100/100, including repaired equipment row projection and native-save-directory round-trip. The input archive remains unchanged.
- `node --check` passed for the changed JavaScript modules and test files; `git diff --check` passed.
- Four focused event-78/event-81/season-recovery fixture cases pass. The season-recovery test now supplies a known non-trigger event-78 state for the preceding person, so the intended later person reaches recovery; the fresh-founder case still records the actual event-78 stop, and a separate direct event-81 case verifies missing sex data stops at cleanup before RNG.
- Two additional reachability fixtures were corrected: the season-recovery case gives the preceding person a known non-trigger event-78 state, and the annual type-0 gate case uses an empty roster so unresolved person.adday RNG cannot mask the year-boundary check. Both focused cases pass.
- After the equipment, W6 cwtime, event-78/event-81, season-recovery, and annual-gate fixtures were corrected, the full `test/game.test.mjs` file has 502 pass and 23 fail out of 525. The remaining failures are in defense, event, exploration, and guest-event behaviors and were not triaged in this repair step.
- Full project suite and controlled original-app build 1.368 reload were not run.

## Remaining limits

This corrects the static field mapping and local projection for this repair path. Native runtime eligibility, exact UI output, and original-app save/reload acceptance remain unverified. Replica matrix row 7 (Equipment) and row 15 (Save compatibility) remain `PARTIAL_MODELED`; this does not establish overall behavior equivalence.
