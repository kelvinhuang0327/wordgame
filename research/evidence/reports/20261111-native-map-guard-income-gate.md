# Native float-map xun settlement

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica matrix row 10: resource settlement in `advanceSeason` when an imported
native float dictionary is retained but its live projection is absent, plus
the local guard-income estimate that previously wrote into native balances.

## Native evidence

- The pinned `root.ctoday` call chain invokes `cw2speed` through `cw6speed`
  once per xun. The pinned `cw2speed` path reads `ints.w2`, writes
  `money`/`moneyspeed` when `w2 >= 1`, and always writes
  `people`/`peoplespeed`.
- The pinned `cw3speed` and `cw4speed` methods write the float32 products of
  their configured counts and rates to `grass0`/`grass0speed` and
  `rock0`/`rock0speed`. Native import projects `ints.w3`/`ints.w4` into the
  corresponding `workforceCounts`.
- The work-role analysis maps native job `-1` to an exorcism-team combat role.
  It is separate from the W2 count and does not establish guard income.

Sources: `research/evidence/native-work-system-analysis.json`,
`research/evidence/native-work-global-constants-analysis.json`,
`research/evidence/native-combat-eligibility-analysis.json`, and
`src/native-save-import.mjs`.

## Change and regression coverage

- A retained native float map is now hydrated before the xun resource methods
  run. The mapped W2, W3, and W4 ledger updates run against that map, and the
  existing mapped W3/W4 target-progress path can read it during the same xun.
- Native float-map states no longer receive the local estimate of 2 stones and
  5 protected people per guard. The ordinary local prototype without a native
  float map retains its estimated guard and work output.
- Regression coverage includes live and retained maps, exact W2/W3/W4 deltas,
  projection synchronization, and the missing-W5-slot case where a generic
  local manager must not invent native target costs or progress.

## Verification

- Focused native-work, retained-map, guard, and workshop command:
  `node --test --test-reporter=spec --test-name-pattern='root.ctoday charges lv_money before cday and updates nomoney from the money balance|native guest cultivation pays the cday fee once from the retained money balance|root.ctoday checklive prepass retires a flying guest before cday maintenance|advanceSeason hydrates retained balances without prototype guard income before cday costs|retained native float maps use the exact W3 rate before workshop settlement|advanceSeason does not fabricate unrecovered native day events|retained native balances do not receive prototype workshop costs without native W5 slots|advanceSeason hydrates retained native float maps before W2-W4 settlement|live or retained native float ledgers do not receive estimated guard income|cw2speed applies imported w2 float ledgers before later work and defaults missing count to zero|w3/w4 add float32 work products once per xun to known native ledgers|w5/w6 settle fixed float ledgers once per xun by native affordable count|W3 cwtime target output is available to same-xun W5 affordability|native workshop|season assignment produces resources' test/game.test.mjs`
- Focused result: 17 passed, 0 failed, 433 unrelated tests skipped.
- `node --check src/game.mjs` and `node --check test/game.test.mjs` passed.
- Full test suite was not run.

## Limits

This fixes settlement against a retained native float map for the mapped xun
work methods and removes one synthetic guard estimate. Controlled original-app
settlement, UI, save/reload, Unity RNG, and complete work/economy parity remain
unverified. Replica matrix row 10 remains `PARTIAL_MODELED`.
