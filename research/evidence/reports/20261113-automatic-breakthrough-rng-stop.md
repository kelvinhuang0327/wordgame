# Automatic breakthrough shared RNG stop

Date: 2026-11-13

## Finding

`advanceSeason` consumes the automatic breakthrough roll before calling the native `person.lvup` model. An invalid sample leaves the branch unresolved. A valid sample can still lead to an unresolved native-input result, including incomplete tags or success/death-rate inputs. Before this change, both paths continued to later people even though the shared Unity RNG prefix was unresolved.

## Change

`src/game.mjs` now marks the shared adday RNG stream unresolved after an invalid automatic breakthrough sample. It also stops after an unresolved native-input result and records the one known draw that preceded that result. The current person's known experience prefix remains applied; its mutually exclusive breakthrough/recovery suffix is skipped, and later non-pet roster entries do not consume the uncertain stream.

This is a conservative prototype boundary. It does not claim that the native application halts the roster or that the model reproduces Unity's RNG state.

## Focused verification

- `node --test --test-name-pattern='advanceSeason stops the disciple tail when the automatic breakthrough roll is invalid|advanceSeason stops shared RNG after an automatic breakthrough uses incomplete native inputs' test/game.test.mjs` — both focused regressions pass.
- `node --check src/game.mjs test/game.test.mjs` — pass.
- `git diff --check` — pass.

No full-suite run or controlled build 1.368 replay was performed. Growth/breakthrough and overall behavior remain partial; the 27-row matrix remains open.
