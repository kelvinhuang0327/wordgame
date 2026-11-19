# Native equipment soul-field knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The same-build Cpp2IL `equip` declaration identifies `soulb` as a Boolean at `+0x29` and `soul` as an Int32 at `+0x54`. The recovered `person.addday` path checks `soulb == false`, increments `soul` by `dns.lv_soul[level]`, and sets `soulb = true` at the threshold. Import previously coerced missing/malformed `soulb` to `false` and defaulted missing/malformed `soul` to zero, which could display or advance invented progress.

## Repair

- Equipment import now preserves safe fallbacks and records `nativeSoulbKnown` and `nativeSoulKnown` separately. Invalid/missing `mar`, `soulb`, and `soul` no longer use JavaScript truthiness or integer fallback as evidence; unknown `mar` and `soul` project to `false` and `0` respectively.
- `getNativeEquipmentSoulProgress` and `advanceNativeEquipmentSoulProgression` stop when either imported soul field is explicitly unknown. The progression does not increment the saved counter or consume soul-face RNG in that case.
- Successful local soul progression marks its written `soulb` flag known. Native repair instead clears `mar` and sets the separate `onchange` field; it does not write `soulb`, so repair leaves an unknown `soulb` marker unknown. Save validation checks the soul markers, and sparse archive projection will not synthesize an equipment row with an explicitly unknown soul field.
- Earlier browser saves containing imported equipment but lacking the newer certainty markers are migrated to unknown for `mar`, `soul`, and `soulb`, rather than trusting the old fallback values.
- Equipment library and equipped-item summaries distinguish an unverified `soulb` field from a known `soulb=true` whose source remains unresolved.

## Focused verification

- Combined equipment behavior regressions: 11 selected tests passed; 507 filtered.
- Equipment library UI and damage-state regressions: 2 selected tests passed; 132 filtered.
- Native archive projection: 1 selected test passed; 97 filtered.
- Native import and legacy-save certainty regressions (missing and malformed `mar`, `soulb`, and `soul`): 2 selected tests passed; 91 filtered.
- `node --check` and `git diff --check` passed after implementation.
- No full suite or original build 1.368 replay was run.

## Remaining limits

This establishes local knownness handling for the recovered soul path, not rendered or save/reload parity with the original app. Replica matrix rows 7 (Equipment) and 15 (Save compatibility) remain partial; the repair does not close either row or establish whole-app equivalence.
