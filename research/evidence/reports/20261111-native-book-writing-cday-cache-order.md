# Native book-writing cday cache order

Date: 2026-11-11 (Asia/Taipei)

## Change

The pinned native order is `root.ctoday → root.ccrect1 → person.cday → person.adday`. `advanceSeason` now refreshes each eligible person's mapped success-rate, death-rate, and experience-rate caches at the per-person cday point. The corresponding adday progression reuses the cday experience result instead of calculating it later in the adday remainder. Estimated success/death rates remain marked unknown for native archive projection.

The book-writing analyzer previously assumed an obsolete `advanceSeason(..., rng = Math.random)` signature. Its source-boundary matcher now accepts the current RNG default, and it asserts that cday cache updates occur after the per-person gate and before adday consumes experience.

## Verification

- `npm run analyze:book-writing`: PASS; native mainloop/ctoday order, ccrect1 writer settlement, and prototype cday cache order verified.
- `npm run analyze:book-generation`: PASS.
- Focused writer/generation/naming checks: 13/13 passed; 443 unrelated tests skipped.
- Sparse-repair import/candidate checks: 1/1 each.
- Focused cday cache/estimated-rate regression: 1/1 passed.
- JavaScript syntax checks and analysis JSON parse: PASS.
- Full test suite: NOT RUN. No original-app interaction was performed.

## Remaining scope

Fresh founder cday rate refresh is now covered, but its sex code remains unknown. The modeled event-81 adday gate therefore stops before experience gain; no gain is invented past that boundary. Original-app progression, RNG parity, and full book output remain unverified. Matrix row 17 remains `PARTIAL_MODELED`.
