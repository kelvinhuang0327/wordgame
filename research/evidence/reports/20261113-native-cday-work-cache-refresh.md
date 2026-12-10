# Native cday work-cache refresh

## Scope

This change addresses stale post-cday person work-rate caches across matrix rows 8 (Secret-realm exploration), 10 (Work and economy), and 17 (Sect-wide technique writing). It does not claim original-app parity or close those rows.

## Local evidence

`research/evidence/native-person-effect-vectors-analysis.json` records `person.cday` formulas and the destination `person._work[2]` at array element offset `+0x28`; its source listing hash is `e6afa9de9f234d283889c1534d98adbf60dc65d5442bde5e3892b93a50b8b0be`. The paired disassembly report identifies the store at `0x00B41A08` and documents the effect-vector and non-guest root-effect terms. The same analysis maps cday's `_work[3..6]` writes. These are static, hash-pinned findings, not observed app output.

## Change

After each modeled cday refresh, the prototype now writes the current formula projection into `_work[2..6]`, including when inputs are incomplete. It retains the existing estimated marker for uncertain values. It no longer carries imported or prior-season rates forward as if they were the post-cday cache. The focused regression starts from imported values of 137.5 for `_work[2..6]`, runs cday with unresolved root-effect certainty, and confirms all five become the current 100% projections with `estimated: true`.

## Verification

- Focused `test/game.test.mjs` selection for cday work-rate formulas, provenance, cday order, and imported-cache replacement — pass (7 selected, 495 skipped).
- `node --check src/game.mjs` — pass.
- `node --check test/game.test.mjs` — pass.
- `git diff --check` — pass.

## Remaining gap

The native build 1.368 app/runtime is unavailable, so the projection has not been compared with a controlled cday output. Incomplete effect/book/equipment/legacy inputs remain estimated. Team aggregation, settlement behavior, RNG state/call order, and secret-realm runtime parity remain unresolved; rows 8, 10, and 17 stay partial (row 8 remains `PARTIAL_PLAYABLE_ESTIMATE`).
