# Championship picker fixtures provide explicit live-state inputs

Date: 2026-11-13

## Finding

The championship regressions exposed four failures in test fixtures, not in
the picker implementation. The known-master fixtures omitted `fly`, so the
fail-closed picker correctly returned `partial-master-roster` before offering
the selected master. The pinned candidate-flow analysis maps the master picker
through `root.setjobbts` and `root.checklivewithonevent`; a fixture that intends
to exercise the eligible branch must provide the full live-state booleans.

## Change

The affected championship fixtures now set `fly: false` for eligible masters,
apprentices, and the departed apprentice. Product code remains fail-closed when
any live-filter input is missing or unknown.

## Verification

- Four focused master-eligibility, candidate, and callback tests pass.
- The broader selected book/championship game, UI, and naming regression
  selection passes.
- `npm run analyze:championship-candidate-flow --silent` passes against the
  pinned build 1.368 inputs.
- Full suite and controlled original-app replay were not run.

The row remains `PARTIAL_MODELED`; roster-order, tournament outcome, Unity RNG,
and original-app rendering/callback parity remain unresolved.
