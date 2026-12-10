# Native equipment `mar` knownness consumers

Date: 2026-11-14 (Asia/Taipei)

## Finding

The native equipment importer preserves a safe Boolean projection for `mar` and separately records certainty in `nativeMarKnown`. When the source field is absent or malformed, `mar: false` is only a placeholder. Several consumers treated that placeholder as proof that the item was undamaged.

## Repair

- Equipment effect totals, free-equipment recounting, championship prize candidates, repair, sale previews, and breakthrough-death-rate supplementation now honor the knownness marker.
- Wedding family-equipment selection and adday free-equipment scanning now stop with incomplete/unknown results when `mar` is explicitly unknown. They do not transfer or select the item based on the fallback value.
- Sparse archive projection refuses to synthesize a generated native equipment row when `nativeMarKnown` is explicitly false.
- Legacy browser saves with native import metadata but without the per-item certainty markers now migrate `mar`, `soul`, and `soulb` to explicit unknown states; the migration leaves the input save unchanged.
- The equipment library identifies unknown damage state and does not expose repair or sale-estimate actions for it.
- Regression coverage exercises the importer marker, UI disclosure, archive projection, prize/recount/effect paths, repair/sale paths, and wedding/adday candidate paths.

## Focused verification

- Combined equipment behavior regressions: 11 selected tests passed; 507 filtered.
- Equipment library UI and damage-state regressions: 2 selected tests passed; 132 filtered.
- Native archive projection: 1 selected test passed; 97 filtered.
- Native import and legacy-save certainty regressions: 2 selected tests passed; 91 filtered.
- `node --check` passed for changed modules/tests; `git diff --check` passed.
- No full suite or native build 1.368 replay was run.

## Remaining limits

This repairs local certainty handling and save-projection safety only. The original app/build 1.368 is unavailable for controlled input/output, UI, or save/reload comparison. Replica matrix rows 7 (Equipment), 13 (Social relations), 15 (Save compatibility), and 18 (Sect championship) remain partial; this work does not close those rows or establish overall behavior equivalence.
