# Native save family-field projection

Date: 2026-11-11 (Asia/Taipei)

## Scope

Replica matrix row 15, projection of a modeled family-code change from an
imported live-person record into the copied `livepersons_n_value` archive row.

## Native field evidence

- The pinned build 1.368/build 4 `person.cs` declares `_fami` as an Int32 at
  offset `0x94`; the public `fami` property reads and writes that field.
- The matching ARM64 `person.set_fami(Int32)` body stores the input at
  `person + 0x94` and writes `true` to `onchange` at `person + 0x10`.
- `src/native-save-import.mjs` maps the decoded source `_fami` value to the
  local `person.fami` value.

## Change

The live/death-snapshot scalar projection now copies a changed `_fami` only
when both the source value and local value are valid Int32s. For a changed
family value, it mirrors `person.set_fami` by setting the copied row's boolean
`onchange` to true. Invalid, missing, or out-of-range values remain as they
were, and the source archive remains immutable.

## Verification

- Focused regression: `node --test --test-reporter=spec --test-name-pattern='native live-person archive projection persists changed family codes' test/native-archive-view.test.mjs` — 1 passed, 46 skipped.
- Archive view/UI suites: `node --test --test-reporter=spec test/native-archive-view.test.mjs test/native-archive-ui.test.mjs` — 56 passed.
- Full suite: `npm test` — 1,042 passed, 0 failed, 0 cancelled, 0 skipped.
- Current source hashes are recorded in `research/evidence/validation.json` under
  `native_live_person_family_projection_20261111`.

## Limits

This adds the exact `_fami` field to the decoded JSON archive projection. It
does not establish generated `.sa` acceptance, native App reload behavior,
complete relationship-array projection, or overall save compatibility.
Replica matrix row 15 remains `PARTIAL_MODELED`.
