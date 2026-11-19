# Native equipment level and subtype knownness

Date: 2026-11-14 (Asia/Taipei)

## Finding

The native importer previously substituted level `0` and subtype `0` when an equipment row omitted or malformed `level` or `type1`. Those safe display values could then be mistaken for saved native data. The recovered `person.addday` soul path indexes `dns.soul` by `equip.level` (`research/evidence/native-equipment-soul-progression-analysis.json`, equipment `level` at `+0x50`). The recovered `person.ccond` analysis reads the fifth equipped object's Int32 at `+0x30` for c4; it identifies `equip.type1` as the best-supported field mapping while noting its product label remains inferred (`research/evidence/native-person-ccond-analysis.json`).

## Repair

- Equipment import now sets `nativeEquipmentLevelKnown` only for an Int32 level in the recovered 0–7 domain, and `nativeType1Known` only for an Int32 subtype within that category's recovered subtype range. Safe fallback values remain available to render and serialize local saves, but are not treated as native truth.
- Older imported browser saves missing either marker migrate the field to unknown. The migration does not mutate the caller's saved object.
- Unknown level blocks sale valuation, repair recipe selection, soul progress, wedding equipment history, championship candidate generation, and level-dependent UI output.
- The championship picker keeps unknown-level stock visible but disables candidate generation and explains why until the source tier is known.
- Unknown type1 keeps fifth-slot c4 selectors unresolved during import and later equipment changes, and blocks generated-equipment archive projection.
- The storage UI labels both unknown values instead of showing the fallback subtype or tier as confirmed.

## Focused verification

- Game behavior: 5 selected tests passed; 515 filtered.
- Native import and prior-save migration: 3 selected tests passed; 92 filtered.
- Equipment and championship UI: 2 selected tests passed; 132 filtered.
- Native archive projection: 2 selected tests passed; 97 filtered.
- `node --check` on all four changed source modules and four changed test modules passed; `git diff --check` passed.
- No full suite or controlled build 1.368 replay was run.

## Remaining limits

This repairs local handling of missing or malformed imported fields. It does not verify native runtime output, Unity RNG parity, or save/reload acceptance in the original app. Replica matrix rows 7 (Equipment), 15 (Save compatibility), and 18 (Sect championship) remain partial; no row is closed by this repair.
