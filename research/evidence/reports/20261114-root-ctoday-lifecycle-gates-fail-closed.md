# root.ctoday lifecycle gates fail closed

Date: 2026-11-14 (Asia/Taipei)

## Finding

The hash-pinned `root.ctoday` control-flow summary in `research/evidence/native-adday-pet-generation-analysis.json` distinguishes pet, live guest, resident, flying, and leave-event routes. Pet records call `addage` and bypass both `addday` sites. Live guests call `cday` then `addday`; residents do so only when non-flying, live, and not leaving. Flying people and dead non-leavers advance without those calls; live or dead leavers take `leaveevent`.

The importer retains raw lifecycle fields and marks malformed or missing values unknown, but projects them through `Boolean(...)`. The xun loop previously used those projections directly, so malformed truthy values could enter native routes, while dead non-leavers could incorrectly run a leave-event timer.

## Repair

- Resolve each `root.ctoday` route from exact imported Boolean or `0`/`1` source values. Keep the existing false-default convention only for prototype-created people without an imported snapshot.
- Stop the affected person and the later shared-RNG tail when a required imported gate is unknown; report the field and route boundary.
- Run `cday/adday` only for the resolved guest or resident routes. Restrict non-guest growth to residents, run `leaveevent` only for the resolved leave route, and advance-only skip flying people, dead guests, and dead non-leavers.
- Make `isNativeCheckliveEligible` reject incomplete imported checklive inputs before applying a projected flying side effect.

## Verification and limits

- Focused `test/game.test.mjs` selection: 10 passed, 0 failed; covers malformed `_live`, dead non-leaver routing, an irrelevant unknown `_fly` on a dead non-leaver, flying side effects, guest/resident cday paths, and existing fee handling.
- Focused `test/native-save-import.test.mjs` selection: 2 passed, 0 failed; covers missing lifecycle fields and exact numeric Boolean representations.
- Focused `test/game-event71.test.mjs` selection: 4 passed, 0 failed; covers the live/dead leave-event branch and its position before later adday RNG.
- `node --check src/game.mjs` and `node --check test/game.test.mjs`: passed.
- No full suite or original build 1.368 app replay was run. The repair follows the hash-pinned static route evidence; RNG parity and full application equivalence remain unresolved.
