# Native experience guard for incomplete save inputs

Date: 2026-11-10 (Asia/Taipei)

## Scope

`calculateNativeExperienceSpeed` returns `null` when a native experience input
is missing, including the numeric linggen, effect-vector provenance, partner
state, or (for non-guests) root-effect provenance. `advanceSeason` previously
used the local demo estimate whenever that calculation returned `null`, even
for games backed by `nativeSaveMaps.ints`.

## Change

- Local-only prototype games keep their estimated experience gain.
- Native-map games with incomplete experience inputs preserve the existing
  experience value and return an `unknown-native-experience-inputs` entry for
  each affected person. Other mapped xun processing continues.
- The season completion notice reports how many people had unknown native
  experience inputs and that no estimate was applied.
- Known native experience speeds continue through the existing float32 update.
- An already-ready exact native breakthrough gate can still run against the
  unchanged saved experience; this change does not suppress other mapped
  transitions.

## Verification

- `node --check src/game.mjs`: passed.
- `node --check src/main.mjs`: passed.
- Behavioral tests and the full suite were not run for this increment.
- The previously recorded 414 game tests and 125 UI tests predate this change
  and are not evidence for this increment.

## Source hashes

- `src/game.mjs`: `60a3450d7444880ef2492c1a56c99f9f2962cc57645b501c6d9bf0da4f04965c`
- `src/main.mjs`: `6a8883738f5f7d4690ab6f0a16c63c3303ff5ba132ea0560c04e37ed804b52f7`

## Limits

This prevents a local demo estimate from changing an imported native record
when required inputs are missing. It does not reproduce the native experience
increase for those records, so matrix row 3 remains open pending complete
inputs or a source-backed calculation and behavior verification.

## Follow-up: native partner eligibility

The pinned `person.cday` instruction slice calls `root.checklive(person.partner)`
before adding the partner's ten percentage points. The previous calculation
only checked `partner.alive`, so a living guest, pet, departing, event-bound,
or flying partner could receive an unsupported bonus.

- Experience calculation now uses the complete checklive predicate: valid
  dictionary person, not flying, alive, not a pet, not leaving, not event-bound,
  and not a guest. If the partner exists but those fields are not known, the
  speed remains unknown instead of treating defaulted flags as false.
- The importer recognizes native boolean flags serialized as either booleans
  or exact `0`/`1` values for checklive completeness.
- Actual native-map xun and cday refresh paths apply the mapped fly
  `set_live(false)` side effect. Standalone display queries use a side-effect
  free predicate.
- Evidence basis: `native-experience-growth-disassembly.txt` identifies the
  direct `root.checklive` call; `native-book-writing-analysis.json` records the
  same helper's eligibility gates.

### Follow-up verification

- `node --check src/game.mjs`, `src/main.mjs`, and `src/native-save-import.mjs`:
  passed.
- Behavioral tests and the full suite were not run for this follow-up.
- Controlled original-app cday replay was not run.

Current follow-up source hashes:

- `src/game.mjs`: `397fd484b186fb9499af2d7c75be1b1fefbb8e278045674e755d667c7168acfb`
- `src/main.mjs`: `6a8883738f5f7d4690ab6f0a16c63c3303ff5ba132ea0560c04e37ed804b52f7`
- `src/native-save-import.mjs`: `ce9a4a3ed7b47e7fb59620b7b1a5a27ffa12edadb2f2d872fa47fcdb473fdc86`

The exact gain still depends on all cday inputs being known. This change fixes
the partner predicate but does not close matrix row 3 or establish native
runtime parity.

## Follow-up: behavior regression coverage

Date: 2026-11-10 12:42 CST

The current-tree regressions now exercise the changed behavior:

- Five focused `test/game.test.mjs` cases pass. They cover each `root.checklive`
  rejection gate, incomplete partner-state provenance, the fly `set_live(false)`
  side effect through both cday refresh and xun advancement, and preservation of
  native experience when required inputs are unknown. The local-only demo
  estimate remains covered as a separate control.
- One focused `test/native-save-import.test.mjs` case passes. Exact numeric 0/1
  checklive flags are recognized, while an out-of-domain value remains
  incomplete.
- One focused `test/ui.test.mjs` case passes. A native xun with unknown cday
  inputs keeps the saved experience unchanged and shows the user-facing
  no-estimate notice.
- `npm test` passes 1012/1012 tests, with 0 failures, cancellations, or skips
  on Node v20.19.5.
- Syntax checks pass for the changed test files.

This closes the behavioral-test gap for the guard and partner predicate. It
does not supply missing native cday inputs for every imported person, reproduce
those records' exact gain, or establish controlled original-app output parity.
Matrix row 3 therefore remains partial.

Current source and test hashes:

- `src/game.mjs`: `397fd484b186fb9499af2d7c75be1b1fefbb8e278045674e755d667c7168acfb`
- `src/main.mjs`: `6a8883738f5f7d4690ab6f0a16c63c3303ff5ba132ea0560c04e37ed804b52f7`
- `src/native-save-import.mjs`: `ce9a4a3ed7b47e7fb59620b7b1a5a27ffa12edadb2f2d872fa47fcdb473fdc86`
- `test/game.test.mjs`: `273b4fb31066f50cdf00815961e124b79a0bf4d0513685aa935d40bebd693bb3`
- `test/native-save-import.test.mjs`: `589f1b5721f452289a53c576f2ec6595d127f82361eea5a002100126d4d3984e`
- `test/ui.test.mjs`: `e68f7372cf89fbcd71a377aef91ad572350150d4416ea769f4ac8dad958ee37f`
