# Native person age Int32 save validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The installed `person._age` field is a signed Int32 at offset `+0x6C`, exposed through the `age` property. `isValidGameSave` rejected negative and fractional ages, and checked the upper bound only when `nativeAgeKnown` was true. An otherwise valid local save with an unmarked age of `0x80000000` therefore passed validation.

## Repair

- All present `age` values now use the shared nonnegative signed-Int32 validator, regardless of provenance marker.
- Added a regression covering age 0, `0x7fffffff`, and `0x80000000` with the provenance marker absent.

## Evidence

- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs` declares `_age` as `int` at `+0x6C` and exposes `int age` getter/setter properties.
- Native import preserves unsupported source ages as display-safe zero with `nativeAgeKnown=false`, so this validation constrains the local serialized value without claiming malformed source parity.

## Verification and limits

- Before the repair, the focused regression failed because `0x80000000` was accepted when the age-knownness marker was absent.
- Focused age-boundary and tag-boundary regressions: PASS after repair.
- Source/test syntax and scoped diff checks: PASS.
- Original build 1.368 save import/reload is unavailable. Matrix row 15 remains partial.
