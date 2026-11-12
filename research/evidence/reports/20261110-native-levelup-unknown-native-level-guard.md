# Native level-up guard for missing `_level_l`

Date: 2026-11-10 (Asia/Taipei)

## Scope

The build-pinned `person.canlvup` analysis establishes the exact predicate as
`_exp >= dns.exp[_level_l]`. A prototype `realm` is not the native table
index. Previously, records without `nativeLevelL` could use the realm-based
prototype threshold even when they carried native save maps, enabling an
unsupported level-up.

## Change

- Native save context now requires a valid `nativeLevelL` for the exact
  `dns.exp` threshold. Missing, invalid, or out-of-range native levels keep the
  threshold unknown and do not authorize manual or automatic breakthrough.
- Local-only prototype saves retain the existing realm-based estimate so the
  demo progression remains playable; this estimate is not used for native
  save maps.
- The roster, breakthrough panel, overview, and disciple detail show `未知`
  and zero progress when the native threshold is unknown, instead of showing
  the realm estimate as a native threshold or implying the meter is complete.
- Stale fee and breakthrough test fixtures now provide native-level inputs
  when asserting exact native-index behavior.

## Verification

- Test-first regressions failed against the old behavior: a missing native
  level displayed threshold `100`, enabled breakthrough, and reported it
  ready at `1,000,000` experience.
- `node --test --test-reporter=spec test/game.test.mjs`: 414 passed, 0 failed,
  0 skipped.
- `node --test --test-reporter=spec test/ui.test.mjs`: 125 passed, 0 failed,
  0 skipped.
- `node --check src/game.mjs`, `src/main.mjs`, `test/game.test.mjs`, and
  `test/ui.test.mjs`: passed.

## Source hashes

- `src/game.mjs`: `2dac6546702620b1931a42631a7f93c26620a8c76cb510d028267f37263b8862`
- `src/main.mjs`: `bbb8834565fffb16d9bd05e72c50f4e416f84dd3e5d03d863742f87f85e3d545`
- `test/game.test.mjs`: `2e3a3dbc8ac965fa0f7454a4f132298fd9e32b63ffac09f91317a55bb2cbb6ce`
- `test/ui.test.mjs`: `eb57c39a120bf0f645b755d934817ea49ce7f1d18ffb751575db35fa1f863f31`

## Limits

The full project suite and controlled original-app progression replay were not
run for this increment. The local-only prototype estimate remains an explicit
approximation; original-app behavior for missing `_level_l` is still not
observed. This closes one unsupported native fallback, not the full growth and
breakthrough row or overall gameplay equivalence.
