# Native `_work` Single[8] import validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

Cpp2IL declares `person._work` as `System.Single[]` at offset `+0x120`. Native work-rate consumers read individual slots such as `_work[2]` and `_work[3..6]`. The importer previously copied any array without checking its length or value domain, and those consumers accepted a finite slot even when the rest of the source vector was incomplete. For example, a three-element array with `999` at index 2 could be treated as a saved exploration rate.

## Repair

- Import now marks `_work` known only when it contains exactly eight values and every value is a finite number representable in the `Single` range.
- Missing, wrong-length, or malformed vectors project to an empty local vector with `nativeWorkVectorKnown=false`. The original source object remains in `nativeImportedRecord` for archive preservation.
- Exploration and retarspeed consumers do not use saved slots from an unknown vector. Cday refresh also stops instead of treating the empty fallback as an initialized native cache.
- Save validation enforces the knownness marker and requires a known vector to have eight valid `Single`-range values.

## Verification and limits

- Regressions cover missing `_work`, a short vector containing a misleading work-2 value, a string element, and a value outside the finite `Single` range. Each case remains importable, preserves its raw source, and does not return the misleading value as a saved rate.
- Import-boundary regression: PASS (1 selected test with four source variants, 0 failed).
- Existing `_work` cache, retarspeed, and cday regressions: PASS (5 selected, 0 failed).
- Source syntax and scoped `git diff --check` pass.
- Native build 1.368 save reload remains unavailable. Matrix rows 10 and 15 remain partial.
