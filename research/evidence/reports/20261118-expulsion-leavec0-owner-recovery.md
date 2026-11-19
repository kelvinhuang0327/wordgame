# Row 14: Expulsion `leavec0` Equipment Ownership

## Finding

The expulsion model previously changed every equipment record returned by
`getGears()` to owner `-2`. Same-build disassembly shows that
`person.exile()` calls `person.leavec0()` and that `leavec0()` distinguishes
equipment referenced by the five slots from other equipment owned by the
departing person:

- `person.txt:19070` (`0x00B49ACC`) calls `person.leavec0()` at
  `0x00B48910`.
- In `person.txt:16901–17135`, five slot paths load `-2` with `MOVN W1, 0x1`
  and call `equip.set_owner` at `0x00B48A6C`, `0x00B48AFC`, `0x00B48B8C`,
  `0x00B48C1C`, and `0x00B48CAC`.
- The remaining-owned-equipment loop sets `W22` to `-1` at `0x00B48CD0`
  (`MOVN W22, 0x0`) and writes it to the equipment owner field at
  `0x00B48F3C`.
- `equip.txt:189` identifies the shared setter at `0x00B342DC` as
  `equip.set_owner(Int32)`.

## Change

`expelDisciple()` now calls the existing `applyNativeLeavec0()` model after
setting the guest and leave flags. The helper applies `-2` only to equipment
whose slot membership is known, returns known off-slot equipment to owner
`-1`, marks changed ownership as known/dirty, and keeps unknown slot or owner
inputs explicit. The expulsion result exposes `leavec0Result`; unresolved
equipment inputs produce `partial-leavec0` and a message that avoids claiming
complete ownership cleanup. Slot references and effect vectors remain intact.

## Verification

- `node --test --test-reporter=spec --test-name-pattern='expulsion applies|expulsion preserves|native expulsion applies|expulsion does not guess' test/game.test.mjs` — **5 passed, 0 failed, 585 skipped**.
- `node --check src/game.mjs` — passed.
- `node --check test/game.test.mjs` — passed.
- `git diff --check -- src/game.mjs test/game.test.mjs` — passed.

Regression coverage confirms known slotted gear becomes `-2`, known off-slot
owned gear becomes `-1`, and unknown slot membership is not guessed. The full
suite was not run. The original build 1.368 app is unavailable, so original-app
owner `-2` visibility/recovery and controlled input/output parity remain
unverified; Row 14 remains `PARTIAL_MODELED`.
