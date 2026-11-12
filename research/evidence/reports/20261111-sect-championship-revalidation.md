# Sect championship revalidation

Date: 2026-11-11 (Asia/Taipei)

## Local verification

- Focused championship engine regressions: PASS, 7/7.
- Focused championship UI regressions: PASS, 3/3.
- Event 14/15/16 history formatter regressions: PASS, 3/3.
- Candidate-face archive regression: PASS, 1/1.
- `npm run analyze:championtime-controls`: PASS.
- `npm run analyze:championship-prize`: PASS.
- No original-app interaction was performed.

## Analyzer dependency issue and follow-up

The initial 22:09 check stopped because the pinned input digests for the auto-recruitment and item-to-home analysis reports were stale. Row 19's six obsolete source assertions and report digest were refreshed against the current implementation; the item-to-home report was also regenerated. On follow-up, `npm run analyze:championship-candidate-flow` passes with the refreshed upstream digests.

## Remaining scope

Inner-door/help gates, original Unity visual layout and scroll/input order, complete candidate fields, broader setjobbts enumeration, Unity RNG parity, unverified runtime `dns.fueffect` mutation, tournament schedule/results, and original-app behavior remain unresolved. The row callback's native equipment-ID mapping is documented in `20261112-native-championship-prize-row-identity.md`. Matrix row 18 remains `PARTIAL_MODELED`.

## Follow-up verification

- `python3 -B scripts/analyze_native_autorecruitment.py`: PASS.
- `python3 -B scripts/analyze_native_itemtohome_callers.py`: PASS (12 direct calls, seven root event cases).
- `npm run analyze:championship-candidate-flow`: PASS with current upstream report hashes.
- Championship engine/UI/history/archive focused checks remain 7/7, 3/3, 3/3, and 1/1 respectively.
- No original-app interaction was performed; row 18 remains `PARTIAL_MODELED`.
