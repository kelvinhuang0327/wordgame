# Native Single-value import validation

Date: 2026-11-14 (Asia/Taipei)

## Finding

The pinned Cpp2IL `person` declaration identifies `_exp`, `_lvupsrate`, and `_expspeed` as `float`, and `_effect0`, `_effect1`, and `_effect2` as `Single[]`. The importer accepted finite JavaScript numbers such as `1e100`, although they cannot be represented as a finite native Single. Such values could enter required experience/effect state or be mislabeled as saved native rate caches.

## Repair

- A shared import predicate now requires a finite number whose `Math.fround` result is also finite.
- Required `_exp` and 11-slot effect vectors outside that domain are rejected at import.
- Optional `_lvupsrate` and `_expspeed` values outside that domain remain unknown instead of being projected.
- Local save validation applies the same finite-Single bound to projected `person.exp`, `nativeLvupsrate`, `nativeExpSpeed`, `nativeLvupdrate`, person/equipment/book/legacy effect vectors, `rootEffect`, and known `_work` vectors.

## Evidence and verification

- Source declaration: `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/person.cs`, SHA-256 `19f07966fdad16e525b055bd70fd3dbd3425c3a1326b7f3ee42a631c3a674ab7`.
- `.research-cache/cpp2il-output/DiffableCs/Assembly-CSharp/myobj.cs` declares `effect: Single[]` (SHA-256 `d1b11d9e19aab7bbf03ba6cafbd7e8f497d34ba99425480ab85aaac02b8a2be7`); `root.cs` declares `rooteffect: Single[]` (SHA-256 `99fd3822813ed3c1a856e9b5f8488964b69512a6cb75b15064aeb66f60de6b15`).
- Import boundary tests cover out-of-range required experience/effect values and optional rate caches; save validation covers out-of-range cached rates.
- Focused import boundary and canonical import checks: PASS (4 selected, 0 failed).
- Focused native work/cache consumer checks: PASS (6 selected, 0 failed).
- JavaScript syntax checks and scoped `git diff --check`: PASS.

## Limits

This validates type-range handling in the local decoded-save projection. No build 1.368 archive containing these malformed values or original-App load/reload session was available. Matrix rows 7, 10, and 15 remain partial.
